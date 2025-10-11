import json
import os
import re

import requests
import trafilatura
from bs4 import BeautifulSoup

from src.consts import PATH_DATA
from src.utils.logger import LOGGER


def scrap_text_from_url(url: str, max_words: int = 1000) -> str:
    try:
        fetched_text = trafilatura.fetch_url(url)

        if fetched_text:
            extracted_text = trafilatura.extract(fetched_text)

            if not extracted_text:
                return 'Ошибка при получении текста по ссылке. Попробуйте снова'

            words = extracted_text.split()[:max_words] if max_words else extracted_text.split()
            LOGGER.info(f'Scrapped {max_words} words from {url}')

            return ' '.join(words)

    except Exception as e:  # noqa: WPS111
        LOGGER.error(f'Error during url parsing: {e}')
        return ''


def scrap_posts(channel_id: str, topic: str, max_posts: int = 5) -> list[list[str]]:
    os.makedirs(PATH_DATA, exist_ok=True)

    topic = '' if topic == 'без темы' else topic
    cached_file = PATH_DATA / (channel_id + (f'_{topic}' if topic else '') + '.json')  # noqa: WPS509, WPS336
    url = f'https://t.me/s/{channel_id}' + (f'?q=%23{topic}' if topic else '')  # noqa: WPS509, WPS336

    if cached_file.exists():
        LOGGER.info(f'Loaded posts from {cached_file}')

        with open(cached_file, 'r', encoding='utf-8') as file:  # noqa: WPS110
            cached_posts = json.load(file)

    else:
        LOGGER.info(f'No cache file found at {cached_file}')

        posts = scrap_posts_from_url(url, cached_file=cached_file)
        posts = [[post['text']] for post in posts]
        return posts[:max_posts]

    if not cached_posts:
        LOGGER.info(f'Ceche file {cached_file} is empty')

        posts = scrap_posts_from_url(url, cached_file=cached_file)
        posts = [[post['text']] for post in posts]
        return posts[:max_posts]

    last_posts = scrap_posts_from_url(url, max_posts=1)

    if last_posts and (
        not last_posts[0]['date'] != cached_posts[-1]['date']
    ):
        LOGGER.info(f'Detected last post incompatibility between {cached_file} and {url}')

        posts = scrap_posts_from_url(url)
        posts = [[post['text']] for post in posts]
        return posts[:max_posts]

    return cached_posts[:max_posts]


def scrap_posts_from_url(
    url: str,
    max_posts: int = None,
    cached_file: str = None
) -> list[dict[str, str]]:

    try:
        response = requests.get(url, timeout=120)  # noqa: WPS432
        response.raise_for_status()

        soup = BeautifulSoup(response.text, 'html.parser')
        messages = soup.select('.tgme_widget_message')
        messages = messages[:max_posts] if max_posts else messages

        posts = []

        for message in messages:
            text_tag = message.select_one('.tgme_widget_message_text')
            date_tag = message.select_one('time')

            if not text_tag or not date_tag:
                continue

            text = ' '.join(text_tag.stripped_strings)
            date = date_tag['datetime'] if 'datetime' in date_tag.attrs else ''

            post = {
                'text': clean_text(text),
                'date': date
            }

            posts.append(post)

        if cached_file:
            with open(cached_file, 'w', encoding='utf-8') as file:  # noqa: WPS110
                json.dump(posts, file, ensure_ascii=False, indent=2)
                LOGGER.info(f'Saved posts to {cached_file}')

        return posts

    except requests.RequestException as e:  # noqa: WPS111
        LOGGER.error(f'Error during parsing posts from {url}: {e}')
        return []


def clean_text(text: str) -> str:
    text = re.sub(r'http\S+', '', text)
    text = re.sub(r'@\w+', '', text)
    text = re.sub(r'#\w+', '', text)
    text = text.strip()
    return text
