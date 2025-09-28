import json
from typing import Any

import torch
from datasets import Dataset
from sklearn.model_selection import train_test_split
from transformers import GPT2Tokenizer

from src.consts import PATH_DATA
from src.utils.logger import LOGGER


def prepare_data() -> Dataset:
    data_files = list(PATH_DATA.glob('*.jsonl'))

    if not data_files:
        LOGGER.error(f'No data to train at {PATH_DATA}')
        raise FileNotFoundError(f'No data to train at {PATH_DATA}')

    dataset = {
        'prompt': [],
        'completion': []
    }

    for file_name in data_files:
        with open(PATH_DATA / file_name, 'r', encoding='utf-8') as file:  # noqa: WPS110
            for line in file:
                file_data = json.loads(line.strip())

                dataset['prompt'].append(file_data['prompt'])
                dataset['completion'].append(file_data['completion'])

    LOGGER.info('Prepared data')

    return Dataset.from_dict(dataset)


def split_data(dataset: Dataset) -> tuple[Dataset, Dataset]:
    dataset_dict = dataset.to_dict()

    train_indices, val_indices = train_test_split(
        list(range(len(dataset_dict['prompt']))),
        test_size=0.1,
        random_state=12345  # noqa: WPS432
    )

    train_dataset = Dataset.from_dict({
        'prompt': [dataset_dict['prompt'][index] for index in train_indices],
        'completion': [dataset_dict['completion'][index] for index in train_indices]
    })

    val_dataset = Dataset.from_dict({
        'prompt': [dataset_dict['prompt'][index] for index in val_indices],
        'completion': [dataset_dict['completion'][index] for index in val_indices]
    })

    return train_dataset, val_dataset


def tokenize_function(examples: Any, tokenizer: GPT2Tokenizer) -> dict[str, str]:
    texts = [
        prompt + completion
        for prompt, completion in zip(examples['prompt'], examples['completion'])
    ]

    tokenized = tokenizer(
        texts,
        padding='max_length',
        truncation=True,
        max_length=tokenizer.model_max_length
    )

    return {
        'input_ids': tokenized['input_ids'],
        'attention_mask': tokenized['attention_mask']
    }


def add_labels(examples: Any, tokenizer: GPT2Tokenizer) -> dict[str, torch.Tensor]:
    labels = []

    for completion, input_ids in zip(examples['completion'], examples['input_ids']):
        label = [-100] * len(input_ids)  # noqa: WPS435
        completion_ids = tokenizer(completion, add_special_tokens=False)['input_ids']

        if len(completion_ids) > len(label):
            completion_ids = completion_ids[-len(label):]

        label[-len(completion_ids):] = completion_ids  # noqa: WPS362
        labels.append(label)

    return {'labels': labels}


def tokenize_data(dataset: Dataset, tokenizer: GPT2Tokenizer) -> Dataset:
    tokenized_data = dataset.map(
        lambda examples: tokenize_function(examples, tokenizer),
        batched=True,
    )
    tokenized_data = tokenized_data.map(
        lambda examples: add_labels(examples, tokenizer),
        batched=True
    )
    tokenized_data.set_format(
        type='torch',
        columns=['input_ids', 'attention_mask', 'labels']
    )

    return tokenized_data
