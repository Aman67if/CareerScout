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
        tools=[add_nums],
    )
     if res.message.tool_calls:
        args = res.message.tool_calls[0].function.arguments
        result = add_nums(args['a'], args['b'])
        messages = []
        user_message = {
            'role' : 'user',
            'content' : q.query
        }
        messages.append(user_message)
        messages.append(res.message)
        tool_message = {
            'role' : 'tool',
            'content' : str(result)
        }
        messages.append(tool_message)

        res_again = await client.chat(
        model=os.getenv("OLLAMA_MODEL"),
        messages=messages,
        keep_alive=int(os.getenv("OLLAMA_KEEP_ALIVE") or 0),
        tools=[add_nums],
        )

        print(res_again.message.content)
        return {"response": res_again.message.content or ""}

     return {"response": res.message.content or ""}
 
# Scrape Web html endpoint
@app.get("/ask-stream")
async def scrapeWeb():
    pass


def add_nums(a: int, b: int):
    c: int = a + b
    return c
