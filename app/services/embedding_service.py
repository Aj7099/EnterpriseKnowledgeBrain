import httpx


OLLAMA_URL = "http://localhost:11434/api/embeddings"
MODEL_NAME = "nomic-embed-text"


async def generate_embedding(text: str) -> list[float]:
    payload = {
        "model": MODEL_NAME,
        "prompt": text
    }

    async with httpx.AsyncClient() as client:
        response = await client.post(
            OLLAMA_URL,
            json=payload,
            timeout=120.0
        )

        response.raise_for_status()

        data = response.json()

        return data["embedding"]