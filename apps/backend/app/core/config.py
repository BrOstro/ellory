from dotenv import load_dotenv
import os

load_dotenv()  # This loads your .env file

MODEL_NAME = os.getenv("ELLORY_MODEL", "gpt-4o-mini")