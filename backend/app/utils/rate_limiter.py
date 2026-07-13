import time
from collections import defaultdict
from fastapi import Request, HTTPException, status
from typing import Dict, List

class RateLimiter:
    def __init__(self, requests_limit: int = 60, window_seconds: int = 60):
        self.requests_limit = requests_limit
        self.window_seconds = window_seconds
        # In-memory storage mapping IP address -> list of timestamps
        self.client_records: Dict[str, List[float]] = defaultdict(list)

    async def check_rate_limit(self, request: Request):
        """FastAPI dependency to verify client IP request rates."""
        client_ip = request.client.host if request.client else "127.0.0.1"
        current_time = time.time()
        
        # Get request history for this IP
        timestamps = self.client_records[client_ip]
        
        # Clean up timestamps older than the sliding window
        self.client_records[client_ip] = [
            t for t in timestamps if current_time - t < self.window_seconds
        ]
        
        # Check if rate limit exceeded
        if len(self.client_records[client_ip]) >= self.requests_limit:
            raise HTTPException(
                status_code=status.HTTP_429_TOO_MANY_REQUESTS,
                detail="Too many requests. Please slow down and try again later."
            )
            
        # Log current request timestamp
        self.client_records[client_ip].append(current_time)

# Expose a default rate limiter (60 requests per minute)
limiter = RateLimiter(requests_limit=60, window_seconds=60)

async def rate_limit_dependency(request: Request):
    """Dependency to inject rate limiting on critical routes."""
    await limiter.check_rate_limit(request)
