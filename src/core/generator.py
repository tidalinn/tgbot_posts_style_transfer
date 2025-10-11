from openai import OpenAI

from src.configs import ModelConfig
from src.utils.logger import LOGGER


class TextGenerator:
    def __init__(self, model_config: ModelConfig):
        self.config = model_config
        self.client = OpenAI()

    def generate(self, developer_prompt: str, user_prompt: str) -> str:
        LOGGER.info(
            f'Prompt size: developer_prompt = {len(developer_prompt)} | '  # noqa: WPS237
            f'user_prompt = {len(user_prompt) if user_prompt else user_prompt}'  # noqa: WPS237
        )

        try:
            response = self.client.chat.completions.create(
                model=self.config.model,
                messages=[
                    {'role': 'developer', 'content': developer_prompt},
                    {'role': 'user', 'content': user_prompt}
                ],
                timeout=120  # noqa: WPS432
            )

            text = response.choices[0].message.content.strip()  # noqa: WPS219

            LOGGER.info(f'Output: {text}')
            return text

        except Exception as e:  # noqa: WPS111
            LOGGER.error(f'Error during generation: {e}')
            return 'Ошибка при генерации текста. Попробуйте снова'
