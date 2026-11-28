# Interview Questions

## Core system design
1. What does a load balancer do? Compare L4 and L7.
2. Horizontal vs vertical scaling?
3. Explain cache-aside and cache invalidation.
4. What is a CDN and when can it cache redirects?
5. Why use a message queue instead of synchronous processing?
6. Compare database replication and sharding.
7. Explain CAP theorem during a network partition.
8. What is backpressure?
9. What is idempotency and why do retries need it?
10. Compare at-most-once, at-least-once, and effectively-once processing.

## URL shortener
1. How do concurrent servers generate unique codes?
2. Why is a DB unique constraint essential?
3. Why choose 302 over 301?
4. What happens if Redis is unavailable?
5. How do you record click analytics without slowing redirects?
6. When add read replicas or shard?
7. What are risks of sequential Base62 IDs?

## Rate limiter
1. Compare fixed window, sliding window, token bucket, leaky bucket.
2. Why must token updates be atomic?
3. How does Redis Lua avoid race conditions?
4. What happens during Redis failover?
5. Fail open or fail closed?

## Notification service
1. Why return 202 Accepted?
2. Why durable queues and persistent messages?
3. What does manual ACK do?
4. Why can messages be delivered more than once?
5. How do idempotency keys help?
6. How should retries, backoff, and DLQs work?
7. How scale workers from queue depth and oldest-message age?
