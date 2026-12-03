from dotenv import load_dotenv
import os
from huggingface_hub import whoami

load_dotenv()

token = os.getenv("HF_TOKEN")

if token:
    print("Authenticated user:", whoami(token=token)["name"])
else:
    print("HF_TOKEN is missing.")