import asyncio

from app.services.embedding_service import generate_embedding


async def main():

    embedding = await generate_embedding(
        "Enterprise Knowledge Brain"
    )

    print("Embedding generated")
    print("Dimension:", len(embedding))
    print("First 5 values:", embedding[:5])


if __name__ == "__main__":
    asyncio.run(main())