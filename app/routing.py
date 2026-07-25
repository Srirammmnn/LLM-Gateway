import logging
from app.providers import openai, claude, groq

logger = logging.getLogger(__name__)

def determine_primary_model(prompt: str) -> str:
    """
    Determine the primary model based on simple rules.
    If question < 20 words, use Groq.
    Otherwise, use OpenAI.
    """
    word_count = len(prompt.split())
    if word_count < 20:
        return "groq"
    return "openai"

async def route_request(prompt: str) -> dict:
    """
    Routes the request to the appropriate provider and handles fallbacks.
    """
    primary = determine_primary_model(prompt)
    
    if primary == "groq":
        try:
            return await groq.generate(prompt)
        except Exception as e:
            logger.error(f"Groq failed: {e}. Falling back to OpenAI...")
            primary = "openai" # Fallback and continue to openai logic below
    
    # Primary or fallback is OpenAI
    try:
        return await openai.generate(prompt)
    except Exception as e:
        logger.error(f"OpenAI failed: {e}. Falling back to Claude...")
        try:
            return await claude.generate(prompt)
        except Exception as e2:
            logger.error(f"Claude failed: {e2}. Falling back to Groq...")
            return await groq.generate(prompt)
