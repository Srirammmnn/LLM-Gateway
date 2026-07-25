from fastapi import HTTPException
from app.cache import redis_client

async def check_budget(team_id: str, estimated_cost: float, budget_limit: float = 100.0):
    """
    Check if the team has exceeded their budget limit.
    Raises HTTPException if budget is exceeded.
    """
    key = f"budget:{team_id}:spent"
    
    current_spent_str = await redis_client.get(key)
    current_spent = float(current_spent_str) if current_spent_str else 0.0
    
    if (current_spent + estimated_cost) > budget_limit:
        raise HTTPException(
            status_code=402,
            detail=f"Payment Required: Budget exceeded. Spent: ${current_spent:.4f}, Limit: ${budget_limit:.4f}"
        )
    return current_spent

async def update_budget(team_id: str, actual_cost: float):
    """
    Add the actual cost of the request to the team's spent amount.
    """
    if actual_cost > 0:
        key = f"budget:{team_id}:spent"
        await redis_client.incrbyfloat(key, actual_cost)
