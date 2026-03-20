import json

from motor.motor_asyncio import AsyncIOMotorDatabase

from app.chat.llm_client import chat_completion, get_embedding
from app.chat.vector_search import search_similar
from app.chat.function_registry import TOOLS
from app.services.springboot_client import get_springboot_client

SYSTEM_PROMPT = """You are a helpful support assistant. You answer user questions using the knowledge base context provided below.

Rules:
1. Answer based on the provided context whenever possible.
2. If the user asks about real-time personal data (medications, appointments, profile), use the available tools to fetch it.
3. If you don't have enough information, say so honestly rather than making up answers.
4. Be concise and helpful.

Knowledge Base Context:
{context}
"""

# Maps function names from the registry to actual callable methods
TOOL_HANDLERS = {
    "get_user_medications": lambda client, args: client.get_user_medications(
        args["user_id"]
    ),
    "get_user_appointments": lambda client, args: client.get_user_appointments(
        args["user_id"]
    ),
    "get_user_profile": lambda client, args: client.get_user_profile(
        args["user_id"]
    ),
}


def _build_context(results: list[dict]) -> str:
    if not results:
        return "No relevant knowledge base entries found."
    parts = []
    for i, r in enumerate(results, 1):
        parts.append(f"[{i}] Q: {r.get('question', 'N/A')}\nA: {r.get('answer', 'N/A')}")
    return "\n\n".join(parts)


async def run_rag_chain(
    db: AsyncIOMotorDatabase,
    user_message: str,
    user_id: str,
    chat_history: list[dict] | None = None,
) -> dict:
    # 1. Embed the user query
    query_embedding = await get_embedding(user_message)

    # 2. Vector search in MongoDB Atlas
    search_results = await search_similar(db, query_embedding)

    # 3. Build context from search results
    context = _build_context(search_results)

    # 4. Construct messages
    system_msg = SYSTEM_PROMPT.format(context=context)
    messages = [{"role": "system", "content": system_msg}]

    if chat_history:
        messages.extend(chat_history[-10:])  # Keep last 10 messages for context

    messages.append({"role": "user", "content": user_message})

    # 5. Call LLM with tools
    response = await chat_completion(messages, tools=TOOLS)
    assistant_message = response.choices[0].message

    # 6. Handle tool calls (function calling loop)
    max_iterations = 5
    iteration = 0
    while assistant_message.tool_calls and iteration < max_iterations:
        iteration += 1
        messages.append(assistant_message.model_dump())

        springboot = get_springboot_client()
        for tool_call in assistant_message.tool_calls:
            fn_name = tool_call.function.name
            fn_args = json.loads(tool_call.function.arguments)

            # Inject user_id if the tool expects it and it wasn't explicitly provided
            if "user_id" in fn_args and fn_args["user_id"] in ("", "current_user"):
                fn_args["user_id"] = user_id

            handler = TOOL_HANDLERS.get(fn_name)
            if handler:
                result = await handler(springboot, fn_args)
            else:
                result = {"error": f"Unknown function: {fn_name}"}

            messages.append(
                {
                    "role": "tool",
                    "tool_call_id": tool_call.id,
                    "content": json.dumps(result),
                }
            )

        response = await chat_completion(messages, tools=TOOLS)
        assistant_message = response.choices[0].message

    # 7. Return response with sources
    sources = [
        {"question": r.get("question", ""), "score": r.get("score", 0)}
        for r in search_results
    ]
    return {
        "response": assistant_message.content or "I'm sorry, I couldn't generate a response.",
        "sources": sources,
    }
