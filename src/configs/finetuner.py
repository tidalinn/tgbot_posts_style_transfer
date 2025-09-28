from pathlib import Path
from typing import Union

from omegaconf import OmegaConf

from src.configs.base import BaseValidatedConfig


class FinetunerConfig(BaseValidatedConfig):
    name: str
    learning_rate: float
    per_device_train_batch_size: int
    per_device_eval_batch_size: int
    gradient_accumulation_steps: int
    num_train_epochs: int
    evaluation_strategy: str
    save_strategy: str
    weight_decay: float
    save_total_limit: int
    logging_steps: int
    save_steps: int

    @classmethod
    def from_yaml(cls, finetuner_path: Union[str, Path]) -> 'FinetunerConfig':
        finetuner_config = OmegaConf.to_container(OmegaConf.load(finetuner_path), resolve=True)

        return cls(**finetuner_config)
