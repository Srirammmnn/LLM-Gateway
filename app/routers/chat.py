from fastapi import APIRouter, Header, HTTPException, Depends
from pydantic import BaseModel
from typing import List, Dict, Optional
import time

from app.cache import get_cache, set_cache
from app.rate_limit import check_rate_limit
from app.budget import check_budget, update_budget
from app.routing import route_request
from app.metrics import record_metrics

router = APIRouter()

class ChatMessage(BaseModel):
    role: str
    content: str

class ChatRequest(BaseModel):
    messages: List[ChatMessage]

async def verify_api_key(x_api_key: Optional[str] = Header(None)) -> str:
    if not x_api_key:
        raise HTTPException(status_code=401, detail="Missing API Key")
    # For MVP, api key acts as user/team id
    return x_api_key

@router.post("/v1/chat/completions")
async def chat_completions(request: ChatRequest, api_key: str = Depends(verify_api_key)):
    # 1. Extract prompt (simple join for MVP)
    prompt = " ".join([m.content for m in request.messages if m.role == "user"])
    
    # 2. Rate Limit & Budget Check
    await check_rate_limit(user_id=api_key)
    
    # Estimate cost conservatively as $0.05
    estimated_cost = 0.05
    await check_budget(team_id=api_key, estimated_cost=estimated_cost)
    
    start_time = time.time()
    provider = "unknown"
    model_used = "unknown"
    
    try:
        # 3. Cache Check
        cached_response = await get_cache(prompt)
        if cached_response:
            latency = time.time() - start_time
            record_metrics(provider="cache", model="cache", status="success", 
                           latency=latency, prompt_tokens=0, completion_tokens=0, cost=0.0, team_id=api_key)
            return {"source": "cache", "response": cached_response["text"]}
            
        # 4. Route and generate
        result = await route_request(prompt)
        
        provider = result["provider"]
        model_used = result["model"]
        
        # 5. Update Cache & Budget
        await set_cache(prompt, result)
        await update_budget(team_id=api_key, actual_cost=result["cost"])
        
        # 6. Log Metrics
        latency = time.time() - start_time
        record_metrics(
            provider=provider, 
            model=model_used, 
            status="success", 
            latency=latency,
            prompt_tokens=result["prompt_tokens"],
            completion_tokens=result["completion_tokens"],
            cost=result["cost"],
            team_id=api_key
        )
        
        return {"source": provider, "model": model_used, "response": result["text"]}
        
    except Exception as e:
        latency = time.time() - start_time
        record_metrics(provider=provider, model=model_used, status="error", 
                       latency=latency, prompt_tokens=0, completion_tokens=0, cost=0.0, team_id=api_key)
        raise HTTPException(status_code=500, detail=str(e))
