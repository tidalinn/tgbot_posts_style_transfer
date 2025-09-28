import re

import torch
from transformers import GPT2LMHeadModel, GPT2Tokenizer

from src.configs import ModelConfig
from src.consts import PATH_OUTPUT_MODEL
from src.utils.logger import LOGGER


class TextGenerator:
    def __init__(self, model_config: ModelConfig):
        self.config = model_config
        self.device = torch.device('cuda' if torch.cuda.is_available() else 'cpu')

        self.tokenizer = GPT2Tokenizer.from_pretrained(PATH_OUTPUT_MODEL)
        if self.tokenizer.pad_token is None:
            self.tokenizer.pad_token = self.tokenizer.eos_token

        self.model = GPT2LMHeadModel.from_pretrained(PATH_OUTPUT_MODEL).to(self.device)
        self.model.eval()

    def generate(self, prompt: str) -> str:
        LOGGER.info(f'Input: {prompt}')

        inputs = self.tokenizer(prompt, return_tensors='pt', truncation=True).to(self.device)

        with torch.no_grad():
            LOGGER.info('Generating output...')

            output_ids = self.model.generate(
                **inputs,
                max_new_tokens=self.config.max_new_tokens,
                temperature=self.config.temperature,
                top_p=self.config.top_p,
                no_repeat_ngram_size=self.config.no_repeat_ngram_size,
                repetition_penalty=self.config.repetition_penalty,
                num_return_sequences=self.config.num_return_sequences,
                do_sample=self.config.do_sample,
                pad_token_id=self.tokenizer.eos_token_id
            )

        gen_tokens = output_ids[0][inputs['input_ids'].shape[1]:]
        preds = self.tokenizer.decode(gen_tokens, skip_special_tokens=True).strip()
        preds = self.truncate_to_full_sentence(preds, prompt)

        LOGGER.info(f'Output: {preds}')

        return preds

    def truncate_to_full_sentence(self, text: str, prompt: str, ratio: float = 1.5) -> str:
        max_chars = int(len(prompt) * ratio)

        if len(text) <= max_chars:
            return text

        truncated_text = text[:max_chars]

        match = re.search(r'([.!?])[^.!?]*$', truncated_text)

        if match:
            end_idx = match.end(1)
            return truncated_text[:end_idx].strip()

        return truncated_text.strip()
