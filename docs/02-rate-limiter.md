# 2. Rate Limiter — Design Document

## Requirements

Identify a caller (API key, user, tenant, or IP), enforce configurable quotas, allow/reject each request, report remaining quota/retry timing, and share state across API replicas. Decisions should be low latency and atomic.

## Token bucket algorithm

Each caller has capacity, current tokens, refill rate (tokens/second), and last-update time.

For a request costing `c`:
1. Refill `tokens = min(capacity, tokens + elapsed × refill_rate)`.
2. If tokens ≥ c, subtract c and allow.
3. Otherwise reject and compute retry-after.
4. Persist state atomically.

The Redis Lua script performs read/refill/decision/write as one atomic operation, avoiding concurrent API instances spending the same token.

## API

`GET /api/v1/rate-limit/{client_id}` consumes one token. Allowed requests return remaining tokens; rejected requests return HTTP 429 and `Retry-After`.

## Architecture

Client → load balancer → stateless API instances → Redis (shared bucket state). Redis Cluster can partition keys by client identifier; one client's bucket remains a single key so its Lua operation is atomic.

## Capacity example

Assume 1 million active clients and about 100 bytes logical state/client: approximately 100 MB raw state. Real Redis memory is higher due to object/allocator/fragmentation/replication overhead.

At 20,000 API requests/second, the limiter must process about 20,000 atomic decisions/second. Benchmark the selected Redis topology under realistic key cardinality.

## Reliability and trade-offs

- Fixed window is simple but permits boundary bursts.
- Sliding log is accurate but stores many timestamps.
- Sliding-window counter is an efficient approximation.
- Token bucket permits controlled bursts and smooth refill.
- Leaky bucket smooths output but can add queueing latency.
- Redis centralizes decisions but adds a network hop and availability dependency.
- Fail-open preserves availability but can permit abuse; fail-closed protects sensitive operations but can reject legitimate traffic during Redis outage. Choose per endpoint risk.
- Replication/failover improves availability but may lose the latest state depending on persistence and failover guarantees.
