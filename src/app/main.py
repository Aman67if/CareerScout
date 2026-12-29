from fastapi import FastAPI
from src.schemas.ask_schemas import Query
from src.services.ask_service import ask_service

app = FastAPI()


# Default chat endpoint
@app.post("/ask")
async def ask(req: Query):
    return await ask_service(req)
 
# Scrape Web html endpoint
@app.get("/ask-stream")
async def scrapeWeb():
    return "Hello world"



