import os
from dotenv import load_dotenv
from services import huggingface_config

load_dotenv()

HF_TOKEN = os.getenv("HF_TOKEN")

if HF_TOKEN:
    print("Hugging Face token loaded successfully.")
else:
    print("HF_TOKEN not found in .env file.")
