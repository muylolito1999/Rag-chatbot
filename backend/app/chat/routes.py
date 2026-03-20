import json
from typing import AsyncGenerator

from fastapi import APIRouter, Depends, Request
from sse_starlette.sse import EventSourceResponse

from app.auth.dependencies import get_current_user
from app.chat.rag_chain import run_rag_chain
from app.chat.llm_client import chat_completion, get_embedding
from app.chat.vector_search import search_similar
from app.chat.function_registry import TOOLS
from app.services.springboot_client import get_springboot_client
from app.models.schemas import ChatRequest, ChatResponse

router = APIRouter()

SYSTEM_PROMPT = """You are a helpful support assistant. You answer user questions using the knowledge base context provided below.

Rules:
1. Answer based on the provided context whenever possible.
2. If the user asks about real-time personal data (medications, appointments, profile), use the available tools to fetch it.
3. If you don't have enough information, say so honestly rather than making up answers.
4. Be concise and helpful.

Knowledge Base Context:
{context}
"""


def _build_context(results: list[dict]) -> str:
    if not results:
        return "No relevant knowledge base entries found."
    parts = []
    for i, r in enumerate(results, 1):
        parts.append(f"[{i}] Q: {r.get('question', 'N/A')}\nA: {r.get('answer', 'N/A')}")
    return "\n\n".join(parts)


@router.post("", response_model=ChatResponse)
async def chat(
    request: Request,
    body: ChatRequest,
    user: dict = Depends(get_current_user),
):
    """Non-streaming chat endpoint."""
    db = request.app.state.db
    result = await run_rag_chain(
        db=db,
        user_message=body.message,
        user_id=user["user_id"],
    )
    return ChatResponse(**result)


@router.post("/stream")
async def chat_stream(
    request: Request,
    body: ChatRequest,
    user: dict = Depends(get_current_user),
):
    """Streaming chat endpoint using SSE."""
    db = request.app.state.db

    async def event_generator() -> AsyncGenerator[dict, None]:
        # 1. Embed + vector search
        query_embedding = await get_embedding(body.message)
        search_results = await search_similar(db, query_embedding)
        context = _build_context(search_results)

        # Send sources first
        sources = [
            {"question": r.get("question", ""), "score": r.get("score", 0)}
            for r in search_results
        ]
        yield {"event": "sources", "data": json.dumps(sources)}

        # 2. Build messages
        system_msg = SYSTEM_PROMPT.format(context=context)
        messages = [
            {"role": "system", "content": system_msg},
            {"role": "user", "content": body.message},
        ]

        # 3. First call — check if tools are needed (non-streaming)
        response = await chat_completion(messages, tools=TOOLS, stream=False)
        assistant_message = response.choices[0].message

        # 4. Handle tool calls if needed
        if assistant_message.tool_calls:
            messages.append(assistant_message.model_dump())
            springboot = get_springboot_client()

            for tool_call in assistant_message.tool_calls:
                fn_name = tool_call.function.name
                fn_args = json.loads(tool_call.function.arguments)
                if "user_id" in fn_args and fn_args["user_id"] in ("", "current_user"):
                    fn_args["user_id"] = user["user_id"]

                from app.chat.rag_chain import TOOL_HANDLERS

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

        # 5. Stream the final response
        stream = await chat_completion(messages, stream=True)
        async for chunk in stream:
            if chunk.choices and chunk.choices[0].delta.content:
                yield {
                    "event": "token",
                    "data": chunk.choices[0].delta.content,
                }

        yield {"event": "done", "data": ""}

    return EventSourceResponse(event_generator())
