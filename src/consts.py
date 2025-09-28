import os
from pathlib import Path

PROJECT_NAME = os.getenv('PROJECT_NAME', 'tgbot')
TG_TOKEN = os.getenv('TG_TOKEN')

PATH_PROJECT = Path(__file__).resolve().parents[1]
PATH_PROJECT_ROOT = Path(os.getenv('FP_MODELLING_ROOT', PATH_PROJECT))

PATH_CONFIGS = PATH_PROJECT_ROOT / 'configs'
PATH_DATA = PATH_PROJECT_ROOT / 'data'
PATH_LOGS = PATH_PROJECT_ROOT / 'logs'

PATH_OUTPUT = PATH_PROJECT_ROOT / 'output'
PATH_OUTPUT_CACHE = PATH_OUTPUT / 'cache'
PATH_OUTPUT_LOGS = PATH_OUTPUT / 'logs'
PATH_OUTPUT_MODEL = PATH_OUTPUT / 'finetuned_model'
