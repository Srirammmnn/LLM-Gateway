from anthropic import AsyncAnthropic
from app.config import settings

client = AsyncAnthropic(api_key=settings.anthropic_api_key)

# Basic pricing for claude-3-haiku
PRICE_PER_1K_PROMPT = 0.00025
PRICE_PER_1K_COMPLETION = 0.00125

async def generate(prompt: str, model: str = "claude-3-haiku-20240307") -> dict:
    response = await client.messages.create(
        model=model,
        max_tokens=1024,
        messages=[{"role": "user", "content": prompt}],
        timeout=10.0
    )
    
    text = response.content[0].text
    prompt_tokens = response.usage.input_tokens
    completion_tokens = response.usage.output_tokens
    
    cost = (prompt_tokens / 1000.0) * PRICE_PER_1K_PROMPT + \
           (completion_tokens / 1000.0) * PRICE_PER_1K_COMPLETION
           
    return {
        "text": text,
        "prompt_tokens": prompt_tokens,
        "completion_tokens": completion_tokens,
        "cost": cost,
        "model": model,
        "provider": "claude"
    }
