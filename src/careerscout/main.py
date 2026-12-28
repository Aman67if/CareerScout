from fastapi import FastAPI
from pydantic import BaseModel
from ollama import AsyncClient
from dotenv import load_dotenv
import os

load_dotenv()

client = AsyncClient()

app = FastAPI()

class Query(BaseModel):
    query: str
    
# Default chat endpoint
@app.post("/ask")
async def ask(q: Query) -> dict[str, str]:
     res = await client.chat(
        model=os.getenv("OLLAMA_MODEL"),
        messages=[{"role": "system", "content": os.getenv("OLLAMA_SYSTEM_PROMPT")}, {"role": "user", "content": q.query}],
        keep_alive=int(os.getenv("OLLAMA_KEEP_ALIVE") or 0),
    )
     return {"response": res.message.content or ""}
 
# Scrape Web html endpoint
@app.get("/ask-stream")
async def scrapeWeb():
    pass