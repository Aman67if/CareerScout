import os
from dotenv import load_dotenv

load_dotenv()

OLLAMA_SYSTEM_PROMPT = os.getenv("OLLAMA_SYSTEM_PROMPT")
OLLAMA_MODEL = os.getenv("OLLAMA_MODEL")
OLLAMA_KEEP_ALIVE = os.getenv("OLLAMA_KEEP_ALIVE")
SEARCH_ENGINE_BASE_URL=os.getenv("SEARCH_ENGINE_BASE_URL", "https://html.duckduckgo.com/html/")
SCRAPE_MAX_RESULTS=os.getenv("SCRAPE_MAX_RESULTS", "8")