from pydantic_settings import BaseSettings
from functools import lru_cache


class Settings(BaseSettings):
    # Azure OpenAI
    azure_openai_api_key: str = ""
    azure_openai_endpoint: str = ""
    azure_openai_chat_deployment: str = "gpt-4o"
    azure_openai_embedding_deployment: str = "text-embedding-ada-002"
    azure_openai_api_version: str = "2024-10-21"

    # MongoDB
    mongodb_uri: str = "mongodb://localhost:27017"
    mongodb_db_name: str = "rag_chatbot"
    mongodb_collection: str = "tickets"
    mongodb_vector_index: str = "vector_index"

    # JWT
    jwt_secret: str = "change-me"
    jwt_expiry_hours: int = 24

    # Spring Boot API
    springboot_base_url: str = "http://localhost:8080"

    model_config = {"env_file": ".env", "extra": "ignore"}


@lru_cache
def get_settings() -> Settings:
    return Settings()
