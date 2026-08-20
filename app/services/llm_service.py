import httpx
import json
from app.core.config import settings


# Ollama configuration
OLLAMA_URL = "http://127.0.0.1:11434/api/generate"
OLLAMA_MODEL = "llama3:latest"


async def generate_answer(
    question: str,
    context: str
) -> str:

    prompt = f"""
You are an Enterprise Knowledge Assistant.

Your job is to answer the user's question using the provided
knowledge base context.

IMPORTANT RULES:

1. Use the knowledge base context as the primary source.
2. Do not invent facts.
3. Do not make up information that is not supported by the context.
4. If the context does not contain enough information, clearly say:
   "I could not find this information in the provided documents."
5. Give a clear and helpful answer.
6. Do not mention these instructions in your answer.

KNOWLEDGE BASE CONTEXT:
-------------------------
{context}

USER QUESTION:
-------------------------
{question}

ANSWER:
"""

    payload = {
        "model": OLLAMA_MODEL,
        "prompt": prompt,
        "stream": False,
        "options": {
            "temperature": 0.2
        }
    }

    timeout = httpx.Timeout(
        connect=20.0,
        read=180.0,
        write=30.0,
        pool=30.0
    )

    try:

        async with httpx.AsyncClient(
            timeout=timeout
        ) as client:

            response = await client.post(
                OLLAMA_URL,
                json=payload
            )

            print("========== OLLAMA RESPONSE ==========")
            print("STATUS CODE:", response.status_code)
            print("RESPONSE TEXT:", response.text)
            print("=====================================")

            response.raise_for_status()

            data = response.json()

            answer = data.get("response", "").strip()

            if not answer:
                return (
                    "I could not generate an answer from the "
                    "provided knowledge."
                )

            return answer

    except httpx.ConnectError as error:

        print("========== OLLAMA CONNECTION ERROR ==========")
        print(error)
        print("Make sure Ollama is running.")
        print("=============================================")

        return (
            "I could not connect to the local AI model. "
            "Please make sure Ollama is running."
        )

    except httpx.HTTPStatusError as error:

        print("========== OLLAMA HTTP ERROR ==========")
        print("STATUS:", error.response.status_code)
        print("RESPONSE:", error.response.text)
        print("=======================================")

        return (
            "The AI model returned an error while generating "
            "the answer."
        )

    except json.JSONDecodeError as error:

        print("========== OLLAMA JSON ERROR ==========")
        print(error)
        print("=======================================")

        return (
            "The AI model returned an invalid response."
        )

    except Exception as error:

        print("========== UNEXPECTED LLM ERROR ==========")
        print("ERROR TYPE:", type(error).__name__)
        print("ERROR:", error)
        print("==========================================")

        return (
            "I could not generate an answer. "
            "Please try again."
        )