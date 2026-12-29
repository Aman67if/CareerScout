from dotenv import load_dotenv
import os

load_dotenv()

OLLAMA_SYSTEM_PROMPT = os.getenv("OLLAMA_SYSTEM_PROMPT")
OLLAMA_MODEL = os.getenv("OLLAMA_MODEL")
OLLAMA_KEEP_ALIVE = os.getenv("OLLAMA_KEEP_ALIVE")
