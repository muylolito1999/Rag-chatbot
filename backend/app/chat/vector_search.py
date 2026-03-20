from motor.motor_asyncio import AsyncIOMotorDatabase

from app.config import get_settings


async def search_similar(
    db: AsyncIOMotorDatabase,
    query_embedding: list[float],
    top_k: int = 5,
) -> list[dict]:
    settings = get_settings()
    collection = db[settings.mongodb_collection]

    pipeline = [
        {
            "$vectorSearch": {
                "index": settings.mongodb_vector_index,
                "path": "embedding",
                "queryVector": query_embedding,
                "numCandidates": top_k * 10,
                "limit": top_k,
            }
        },
        {
            "$project": {
                "question": 1,
                "answer": 1,
                "score": {"$meta": "vectorSearchScore"},
                "_id": 0,
            }
        },
    ]

    results = []
    async for doc in collection.aggregate(pipeline):
        results.append(doc)
    return results
