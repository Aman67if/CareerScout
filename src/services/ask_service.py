from ollama import AsyncClient
from src.schemas.ask_schemas import Query
from src.tools.ask_tool import add_nums
from src.app.config import OLLAMA_MODEL, OLLAMA_SYSTEM_PROMPT, OLLAMA_KEEP_ALIVE

client = AsyncClient()

TOOLS = {
    "add_nums": add_nums,
}
MAX_TOOL_TRIES = 5

async def ask_service(q: Query) -> dict[str, str]:
    keep_alive=int(OLLAMA_KEEP_ALIVE or 0)
    messages=[
        {
            "role": "system",
            "content": OLLAMA_SYSTEM_PROMPT 
        }, 
        {
            "role": "user", 
            "content": q.query
        }
    ]

    for _ in range(MAX_TOOL_TRIES + 1):
        res = await client.chat(
            model=OLLAMA_MODEL,
            messages=messages,
            keep_alive=keep_alive,
            tools=list(TOOLS.values()),
        )


        if not res.message.tool_calls:
            return {"response": res.message.content or ""}
        
        messages.append(res.message)

        for tool_call in res.message.tool_calls:
            fn = TOOLS.get(tool_call.function.name)
            if fn is None:
                result = f"Unknown tool: {tool_call.function.name}"
            else:
                try:
                    result = fn(**tool_call.function.arguments)
                except Exception as exc:
                    result = f"Tool error: {exc}"

            messages.append({
                'role' : 'tool',
                "tool_name": tool_call.function.name,
                'content' : str(result)
            })

    return {"response": "Max tool call attempts reached"}

    