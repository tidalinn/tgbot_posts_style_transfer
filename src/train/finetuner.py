import torch
from datasets import Dataset
from transformers import (
    EarlyStoppingCallback,
    GPT2LMHeadModel,
    GPT2Tokenizer,
    Trainer,
    TrainingArguments,
)

from src.configs import FinetunerConfig
from src.consts import (
    PATH_CONFIGS,
    PATH_OUTPUT_CACHE,
    PATH_OUTPUT_LOGS,
    PATH_OUTPUT_MODEL,
)
from src.train.data import prepare_data, split_data, tokenize_data
from src.train.metrics import compute_metrics
from src.utils.logger import LOGGER


def train(config: FinetunerConfig, train_dataset: Dataset, val_dataset: Dataset):  # noqa: WPS213
    device = torch.device('cuda' if torch.cuda.is_available() else 'cpu')
    LOGGER.info(f'Running on {device.type.upper()}')  # noqa: WPS336, WPS237

    model = GPT2LMHeadModel.from_pretrained(config.name, cache_dir=PATH_OUTPUT_CACHE).to(device)
    tokenizer = GPT2Tokenizer.from_pretrained(config.name, cache_dir=PATH_OUTPUT_CACHE)

    tokenized_train = tokenize_data(train_dataset, tokenizer)
    tokenized_val = tokenize_data(val_dataset, tokenizer)

    PATH_OUTPUT_LOGS.mkdir(parents=True, exist_ok=True)

    training_args = TrainingArguments(
        output_dir=PATH_OUTPUT_LOGS,
        learning_rate=config.learning_rate,
        per_device_train_batch_size=config.per_device_train_batch_size,
        per_device_eval_batch_size=config.per_device_eval_batch_size,
        gradient_accumulation_steps=config.gradient_accumulation_steps,
        num_train_epochs=config.num_train_epochs,
        evaluation_strategy=config.evaluation_strategy,
        save_strategy=config.save_strategy,
        weight_decay=config.weight_decay,
        save_total_limit=config.save_total_limit,
        logging_steps=config.logging_steps,
        save_steps=config.save_steps,
        logging_dir=PATH_OUTPUT_LOGS,
        metric_for_best_model='eval_perplexity',
        greater_is_better=False,
        load_best_model_at_end=True
    )

    trainer = Trainer(
        model=model,
        args=training_args,
        train_dataset=tokenized_train,
        eval_dataset=tokenized_val,
        compute_metrics=compute_metrics,
        callbacks=[
            EarlyStoppingCallback(early_stopping_patience=3)
        ]
    )

    LOGGER.info('Started fine-tuning...')

    try:
        trainer.train()

        model.save_pretrained(PATH_OUTPUT_MODEL)
        tokenizer.save_pretrained(PATH_OUTPUT_MODEL)

        LOGGER.info(f'Saved model to {PATH_OUTPUT_MODEL}')

    except Exception as e:  # noqa: WPS111
        LOGGER.error(f'Error during training: {e}')

    LOGGER.info('Finished fine-tuning')


if __name__ == '__main__':
    config = FinetunerConfig.from_yaml(
        finetuner_path=PATH_CONFIGS / 'finetuner.yml'
    )

    dataset = prepare_data()
    train_dataset, val_dataset = split_data(dataset)

    train(config, train_dataset, val_dataset)
