from prometheus_client import Counter, Histogram

# Metrics definition
REQUEST_COUNT = Counter(
    'gateway_request_count',
    'Total number of requests to the LLM Gateway',
    ['provider', 'model', 'status', 'team_id']
)

LATENCY_SECONDS = Histogram(
    'gateway_latency_seconds',
    'Latency of LLM requests in seconds',
    ['provider', 'model', 'team_id']
)

TOKEN_USAGE = Counter(
    'gateway_token_usage_total',
    'Total tokens used',
    ['provider', 'model', 'token_type', 'team_id'] # token_type: prompt, completion
)

COST_TOTAL = Counter(
    'gateway_cost_dollars_total',
    'Total cost incurred in USD',
    ['provider', 'model', 'team_id']
)

def record_metrics(provider: str, model: str, status: str, latency: float, prompt_tokens: int, completion_tokens: int, cost: float, team_id: str):
    REQUEST_COUNT.labels(provider=provider, model=model, status=status, team_id=team_id).inc()
    if status == "success":
        LATENCY_SECONDS.labels(provider=provider, model=model, team_id=team_id).observe(latency)
        TOKEN_USAGE.labels(provider=provider, model=model, token_type="prompt", team_id=team_id).inc(prompt_tokens)
        TOKEN_USAGE.labels(provider=provider, model=model, token_type="completion", team_id=team_id).inc(completion_tokens)
        COST_TOTAL.labels(provider=provider, model=model, team_id=team_id).inc(cost)
