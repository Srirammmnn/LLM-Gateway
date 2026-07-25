from groq import AsyncGroq
from app.config import settings

client = AsyncGroq(api_key=settings.groq_api_key)

# Groq is free in this example
PRICE_PER_1K_PROMPT = 0.0
PRICE_PER_1K_COMPLETION = 0.0

async def generate(prompt: str, model: str = "llama-3.1-8b-instant") -> dict:
    response = await client.chat.completions.create(
        model=model,
        messages=[{"role": "user", "content": prompt}],
        timeout=10.0
    )
    
    text = response.choices[0].message.content
    # Groq returns usage similar to OpenAI
    prompt_tokens = response.usage.prompt_tokens if response.usage else 0
    completion_tokens = response.usage.completion_tokens if response.usage else 0
    
    cost = (prompt_tokens / 1000.0) * PRICE_PER_1K_PROMPT + \
           (completion_tokens / 1000.0) * PRICE_PER_1K_COMPLETION
           
    return {
        "text": text,
        "prompt_tokens": prompt_tokens,
        "completion_tokens": completion_tokens,
        "cost": cost,
        "model": model,
        "provider": "groq"
    }
