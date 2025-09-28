from aiogram import F, Router, types  # noqa: WPS347
from aiogram.filters import CommandStart
from aiogram.types import (  # noqa: WPS458
    InlineKeyboardButton,
    InlineKeyboardMarkup,
)

from src.utils.logger import LOGGER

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

    keyboard = InlineKeyboardMarkup(inline_keyboard=[buttons])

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

        keyboard = InlineKeyboardMarkup(inline_keyboard=[buttons])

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
async def transfer_style(message: types.Message):
    config = start_router.config
    state = user_state.get(message.from_user.id)

    if not state or 'channel_id' not in state:
        await message.answer('Для начала работы вызовите команду /start')
        return

    channel = config.channels[state['channel_id']]
    topic = state.get('topic', 'без темы')

    prompt = f'Стиль: {channel.name}\nТема: {topic}\nТекст: {message.text}\nСтилизированный вариант:'
    stylized = start_router.generator.generate(prompt)

    await message.answer(stylized)

    del user_state[message.from_user.id]  # noqa: WPS420
