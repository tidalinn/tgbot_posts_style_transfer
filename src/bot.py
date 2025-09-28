import asyncio

from aiogram import Bot, Dispatcher

from src.configs import BotConfig
from src.consts import PATH_CONFIGS, TG_TOKEN
from src.core.generator import TextGenerator
from src.routers import start_router
from src.utils.logger import LOGGER


async def run_bot():
    if not TG_TOKEN:
        raise RuntimeError('TG_TOKEN is required')

    config = BotConfig.from_yaml(
        model_path=PATH_CONFIGS / 'model.yml',
        channels_path=PATH_CONFIGS / 'channels.yml'
    )

    bot = Bot(token=TG_TOKEN)
    dispatcher = Dispatcher()
    dispatcher.bot = bot

    start_router.config = config
    start_router.generator = TextGenerator(config.model)

    dispatcher.include_router(start_router)

    LOGGER.info('Bot started')

    await bot.delete_webhook(drop_pending_updates=True)
    await dispatcher.start_polling(bot, skip_updates=True)


if __name__ == '__main__':
    asyncio.run(run_bot())
