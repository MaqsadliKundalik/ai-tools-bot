from dotenv import load_dotenv
import os

load_dotenv()

REPLICATE_API_TOKEN = os.getenv("REPLICATE_API_TOKEN")
BOT_TOKEN = os.getenv("BOT_TOKEN")