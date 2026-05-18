import os

from dotenv import load_dotenv

load_dotenv()
TOKEN = os.getenv('CLOVERBOT__DISCORD_TOKEN', '')
TARGET = int(os.getenv('CLOVERBOT__LOG_TARGET', '0'))

