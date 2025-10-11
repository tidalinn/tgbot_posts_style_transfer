from pathlib import Path
from typing import Optional, Union

import openai
from omegaconf import OmegaConf
from pydantic import BaseModel, ConfigDict


class BaseValidatedConfig(BaseModel):
    model_config = ConfigDict(
        extra='forbid',
        protected_namespaces=()
    )


class ModelConfig(BaseValidatedConfig):
    model: str


class ChannelConfig(BaseValidatedConfig):
    name: str
    topics: Optional[list[str]] = None


class ChannelsConfig(BaseValidatedConfig):
    channels: dict[str, ChannelConfig]


class BotConfig(BaseValidatedConfig):
    model: ModelConfig
    channels: dict[str, ChannelConfig]

    @classmethod
    def from_yaml(cls, model_path: Union[str, Path], channels_path: Union[str, Path]) -> 'BotConfig':
        model_config = OmegaConf.to_container(OmegaConf.load(model_path), resolve=True)
        channels_config = OmegaConf.to_container(OmegaConf.load(channels_path), resolve=True)

        return cls(
            model=ModelConfig(**model_config),
            channels={
                channel_id: ChannelConfig(**channel_data)
                for channel_id, channel_data in channels_config.items()
            }
        )
