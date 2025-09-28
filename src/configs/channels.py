from pathlib import Path
from typing import Optional, Union

from omegaconf import OmegaConf

from src.configs.base import BaseValidatedConfig


class ChannelConfig(BaseValidatedConfig):
    name: str
    topics: Optional[list[str]] = None


class ChannelsConfig(BaseValidatedConfig):
    channels: dict[str, ChannelConfig]

    @classmethod
    def from_yaml(cls, channels_path: Union[str, Path]) -> 'ChannelsConfig':
        channels_config = OmegaConf.to_container(OmegaConf.load(channels_path), resolve=True)

        return cls(
            channels={
                channel_id: ChannelConfig(**channel_data)
                for channel_id, channel_data in channels_config.items()
            }
        )
