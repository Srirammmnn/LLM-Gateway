import asyncio
import httpx
import time

API_URL = "http://localhost:8000/v1/chat/completions"
HEADERS = {
    "x-api-key": "test-team-key",
    "Content-Type": "application/json"
}

async def run_tests():
    async with httpx.AsyncClient(timeout=30.0) as client:
        print("=== Test 1: Short Question (< 20 words) -> Should route to Groq ===")
        start = time.time()
        resp = await client.post(API_URL, headers=HEADERS, json={
            "messages": [{"role": "user", "content": "Explain RAG briefly."}]
        })
        print(f"Status: {resp.status_code}")
        print(f"Latency: {time.time() - start:.2f}s")
        print(resp.json())
        print("\n")

        print("=== Test 2: Same Short Question -> Should be Cached ===")
        start = time.time()
        resp = await client.post(API_URL, headers=HEADERS, json={
            "messages": [{"role": "user", "content": "Explain RAG briefly."}]
        })
        print(f"Status: {resp.status_code}")
        print(f"Latency: {time.time() - start:.2f}s")
        print(resp.json())
        print("\n")

        print("=== Test 3: Long Question (>= 20 words) -> Should route to OpenAI ===")
        start = time.time()
        long_prompt = "Explain RAG in great detail. I need you to explain exactly what it means, how it works, what the benefits are, and the architecture."
        resp = await client.post(API_URL, headers=HEADERS, json={
            "messages": [{"role": "user", "content": long_prompt}]
        })
        print(f"Status: {resp.status_code}")
        print(f"Latency: {time.time() - start:.2f}s")
        print(resp.json())
        print("\n")

if __name__ == "__main__":
    asyncio.run(run_tests())
