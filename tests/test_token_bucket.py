from app.rate_limiter.limiter import RedisTokenBucket

class FakeRedis:
    def register_script(self, script):
        def run(keys, args):
            return [1, 4, 0]
        return run

def test_token_bucket_uses_atomic_script():
    limiter = RedisTokenBucket(FakeRedis(), capacity=5, refill_rate=1)
    result = limiter.allow("test-user")
    assert result["allowed"] is True
    assert result["remaining"] == 4
    assert result["retry_after_seconds"] == 0
