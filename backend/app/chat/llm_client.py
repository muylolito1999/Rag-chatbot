from openai import AsyncAzureOpenAI

from app.config import get_settings

_client: AsyncAzureOpenAI | None = None


def _get_client() -> AsyncAzureOpenAI:
    global _client
    if _client is None:
        settings = get_settings()
        _client = AsyncAzureOpenAI(
            api_key=settings.azure_openai_api_key,
            azure_endpoint=settings.azure_openai_endpoint,
            api_version=settings.azure_openai_api_version,
        )
    return _client


async def get_embedding(text: str) -> list[float]:
    settings = get_settings()
    client = _get_client()
    response = await client.embeddings.create(
        input=text,
        model=settings.azure_openai_embedding_deployment,
    )
    return response.data[0].embedding


async def chat_completion(
    messages: list[dict],
    tools: list[dict] | None = None,
    stream: bool = False,
):
    settings = get_settings()
    client = _get_client()
    kwargs = {
        "model": settings.azure_openai_chat_deployment,
        "messages": messages,
        "temperature": 0.3,
        "stream": stream,
    }
    if tools:
        kwargs["tools"] = tools
        kwargs["tool_choice"] = "auto"

    return await client.chat.completions.create(**kwargs)
