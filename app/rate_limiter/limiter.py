import time
from pathlib import Path
from redis import Redis

from app.config import RATE_LIMIT_CAPACITY, RATE_LIMIT_REFILL_PER_SECOND

LUA_SCRIPT = Path(__file__).with_name("token_bucket.lua").read_text(encoding="utf-8")

class RedisTokenBucket:
    """Distributed token bucket; Redis Lua makes each decision atomic."""
    def __init__(self, redis_client: Redis, capacity: int = RATE_LIMIT_CAPACITY,
                 refill_rate: float = RATE_LIMIT_REFILL_PER_SECOND):
        if capacity <= 0 or refill_rate <= 0:
            raise ValueError("capacity and refill_rate must be positive")
        self.redis = redis_client
        self.capacity = capacity
        self.refill_rate = refill_rate
        self._script = self.redis.register_script(LUA_SCRIPT)

    def allow(self, identifier: str, cost: int = 1):
        if cost <= 0:
            raise ValueError("cost must be positive")
        allowed, remaining, retry_after = self._script(
            keys=[f"rate-limit:{identifier}"],
            args=[self.capacity, self.refill_rate, time.time(), cost],
        )
        return {
            "allowed": bool(int(allowed)),
            "remaining": float(remaining),
            "retry_after_seconds": int(retry_after),
        }
