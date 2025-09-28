import json
import re
from pathlib import Path
from typing import Any, Optional

import requests
from bs4 import BeautifulSoup

from src.configs import ChannelsConfig
from src.consts import PATH_CONFIGS, PATH_DATA
from src.utils.logger import LOGGER


def request_post(channel_id: str, topic: Optional[str] = None):
    url = f'https://t.me/s/{channel_id}' + (f'?q=%23{topic}' if topic else '')  # noqa: WPS336, WPS509

    response = requests.get(
        url=url,
        headers={'User-Agent': 'Mozilla/5.0'},
        timeout=20  # noqa: WPS432
    )
    response.raise_for_status()

    return BeautifulSoup(response.text, 'html.parser')


def extract_post(
    message: Any,
    channel: ChannelsConfig,
    topic: Optional[str] = None
) -> Optional[dict[str, str]]:

    text_tag = message.select_one('.tgme_widget_message_text')

    if not text_tag:
        return None

    text = text_tag.get_text('\n', strip=True)

    if topic:
        prompt = f'Стиль: {channel.name}\nТема: {topic}\nТекст: '
    else:
        prompt = f'Стиль: {channel.name}\nТема: без темы\nТекст: '

    date_tag = message.select_one('time')
    date = date_tag['datetime'] if date_tag and 'datetime' in date_tag.attrs else None

    return {
        'prompt': prompt,
        'completion': clean_text(text),
        'date': date
    }


def clean_text(text: str) -> str:
    text = re.sub(r'http\S+', '', text)
    text = re.sub(r'@\w+', '', text)
    text = re.sub(r'#\w+', '', text)
    text = text.strip()
    return text


def save_posts(path: Path, posts: list[dict[str, str]]):
    with open(path, 'w', encoding='utf-8') as file:  # noqa: WPS110
        for post in posts:
            file.write(json.dumps(post, ensure_ascii=False) + '\n')  # noqa: WPS336

    LOGGER.info(f'Saved {len(posts)} posts to {path}')


def iterate_messages(
    channel_id: str,
    channel: ChannelsConfig,
    posts: list[dict[str, str]],
    topic: Optional[str] = None,
    max_posts: Optional[int] = 50
):
    soup = request_post(channel_id, topic)

    for message in soup.select('.tgme_widget_message'):
        post = extract_post(message, channel, topic)

        if post:
            posts.append(post)

        if len(posts) >= max_posts:
            break

    save_posts(PATH_DATA / f'{channel_id}_{topic}_posts.jsonl', posts)


def scrap_posts(config: ChannelsConfig):
    for channel_id, channel in config.channels.items():
        if channel.topics:
            posts = []

            for topic in channel.topics:
                iterate_messages(channel_id, channel, posts, topic)
                posts = []

        else:
            posts = []
            iterate_messages(channel_id, channel, posts)


if __name__ == '__main__':
    config = ChannelsConfig.from_yaml(
        channels_path=PATH_CONFIGS / 'channels.yml'
    )

    scrap_posts(config)
