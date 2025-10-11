import re

from aiogram import F, Router, types  # noqa: WPS347
from aiogram.filters import CommandStart
from aiogram.types import (  # noqa: WPS458
    InlineKeyboardButton,
    InlineKeyboardMarkup,
)

from src.utils.logger import LOGGER
from src.utils.parser import scrap_posts, scrap_text_from_url

user_state = {}

start_router = Router()
start_router.config = None
start_router.generator = None


@start_router.message(CommandStart())
async def start(message: types.Message):
    config = start_router.config

    LOGGER.info('Got /start command')

    buttons = [
        InlineKeyboardButton(text=channel.name, callback_data=f'channel:{channel_id}')
        for channel_id, channel in config.channels.items()
    ]

    keyboard = InlineKeyboardMarkup(inline_keyboard=chunk_buttons(buttons, 2))

    await message.answer('Выберите канал, в стиле которого нужно стилизовать пост', reply_markup=keyboard)


@start_router.callback_query(F.data.startswith('channel:'))
async def select_channel(call: types.CallbackQuery):
    config = start_router.config
    channel_id = call.data.split(':', 1)[1]
    channel = config.channels.get(channel_id)

    LOGGER.info(f'Selected channel {channel_id}')

    user_state[call.from_user.id] = {'channel_id': channel_id}

    if channel.topics:
        buttons = [
            InlineKeyboardButton(text=topic, callback_data=f'topic:{topic}')
            for topic in channel.topics
        ]

        keyboard = InlineKeyboardMarkup(inline_keyboard=chunk_buttons(buttons, 3))

        await call.message.answer('Выберите тему, в стиле которой нужно стилизовать пост', reply_markup=keyboard)
    else:
        await call.message.answer('Введите текст, который нужно стилизовать')


@start_router.callback_query(F.data.startswith('topic:'))
async def select_topic(call: types.CallbackQuery):
    topic = call.data.split(':', 1)[1]
    state = user_state.get(call.from_user.id)

    LOGGER.info(f'Selected topic {topic}')

    state['topic'] = topic

    await call.message.answer('Введите текст, который нужно стилизовать')


@start_router.message()
async def transfer_style(message: types.Message):  # noqa: WPS210
    config = start_router.config
    state = user_state.get(message.from_user.id)

    if not state or 'channel_id' not in state:
        await message.answer('Для начала работы вызовите команду /start')
        return

    user_prompt = message.text.strip()

    if re.match(r'^https?://', user_prompt):
        LOGGER.info(f'Got url {user_prompt}')
        user_prompt = scrap_text_from_url(user_prompt)

    channel_id = state['channel_id']
    channel = config.channels[channel_id]
    topic = state.get('topic', 'без темы')

    developer_prompt = ' '.join([
        f'Ты - редактор Telegram-канала {channel.name}.',
        '' if topic == 'без темы' else f'Тебе нужно написать пост в стиле {topic}.',
        f'Твои предыдущие посты выглядели так: {scrap_posts(channel_id, topic)}.',
        'Стилизуй текст в стиле указанного канала',
        '' if topic == 'без темы' else ' и темы'
    ])

    stylized = start_router.generator.generate(developer_prompt, user_prompt)

    await message.answer(stylized)

    del user_state[message.from_user.id]  # noqa: WPS420


def chunk_buttons(buttons: list[InlineKeyboardButton], chunk_size: int):
    return [
        buttons[i:i + chunk_size]
        for i in range(0, len(buttons), chunk_size)  # noqa: WPS111
    ]
