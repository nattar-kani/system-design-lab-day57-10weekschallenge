-- KEYS[1] bucket key
-- ARGV[1] capacity, ARGV[2] refill tokens/sec, ARGV[3] unix time, ARGV[4] request cost
local key = KEYS[1]
local capacity = tonumber(ARGV[1])
local refill_rate = tonumber(ARGV[2])
local now = tonumber(ARGV[3])
local cost = tonumber(ARGV[4])

local values = redis.call("HMGET", key, "tokens", "updated_at")
local tokens = tonumber(values[1])
local updated_at = tonumber(values[2])

if tokens == nil then
    tokens = capacity
    updated_at = now
end

local elapsed = math.max(0, now - updated_at)
tokens = math.min(capacity, tokens + elapsed * refill_rate)

local allowed = 0
if tokens >= cost then
    tokens = tokens - cost
    allowed = 1
end

redis.call("HSET", key, "tokens", tokens, "updated_at", now)
local ttl = math.ceil(capacity / refill_rate)
redis.call("EXPIRE", key, math.max(ttl, 1))

local retry_after = 0
if allowed == 0 then
    retry_after = math.ceil((cost - tokens) / refill_rate)
end

return {allowed, tokens, retry_after}
