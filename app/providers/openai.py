from openai import AsyncOpenAI
from app.config import settings

client = AsyncOpenAI(api_key=settings.openai_api_key)

# Basic pricing for gpt-3.5-turbo as an example
PRICE_PER_1K_PROMPT = 0.0015
PRICE_PER_1K_COMPLETION = 0.002

async def generate(prompt: str, model: str = "gpt-3.5-turbo") -> dict:
    response = await client.chat.completions.create(
        model=model,
        messages=[{"role": "user", "content": prompt}],
        timeout=10.0
    )
    
    text = response.choices[0].message.content
    prompt_tokens = response.usage.prompt_tokens
    completion_tokens = response.usage.completion_tokens
    
    cost = (prompt_tokens / 1000.0) * PRICE_PER_1K_PROMPT + \
           (completion_tokens / 1000.0) * PRICE_PER_1K_COMPLETION
           
    return {
        "text": text,
        "prompt_tokens": prompt_tokens,
        "completion_tokens": completion_tokens,
        "cost": cost,
        "model": model,
        "provider": "openai"
    }
