from src.configs.base import BaseValidatedConfig


class ModelConfig(BaseValidatedConfig):
    max_new_tokens: int
    temperature: float
    top_p: float
    no_repeat_ngram_size: int
    repetition_penalty: float
    num_return_sequences: int
    do_sample: bool
