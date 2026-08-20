import httpx


OLLAMA_URL = "http://127.0.0.1:11434/api/generate"
OLLAMA_MODEL = "llama3:latest"


async def rewrite_query(
    question: str,
    conversation_history: str
) -> str:

    # No history means the question is already standalone.
    if not conversation_history.strip():
        return question

    prompt = f"""
You are a search query rewriting assistant.

Your task is to rewrite the user's latest question into
a standalone question that can be used for semantic
document search.

Rules:

1. Preserve the original meaning.
2. Resolve references such as:
   "it", "that", "those", "which one", "this", etc.
3. Use information from the conversation history when
   necessary.
4. Do NOT answer the question.
5. Return ONLY the rewritten question.
6. Keep it concise.

CONVERSATION HISTORY:

{conversation_history}

LATEST USER QUESTION:

{question}

STANDALONE SEARCH QUESTION:
"""

    payload = {
        "model": OLLAMA_MODEL,
        "prompt": prompt,
        "stream": False,
        "options": {
            "temperature": 0.0
        }
    }

    timeout = httpx.Timeout(
        connect=10.0,
        read=120.0,
        write=30.0,
        pool=30.0
    )

    async with httpx.AsyncClient(
        timeout=timeout
    ) as client:

        response = await client.post(
            OLLAMA_URL,
            json=payload
        )

        response.raise_for_status()

        data = response.json()

        rewritten = data["response"].strip()

        return rewritten