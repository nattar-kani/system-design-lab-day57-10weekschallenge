# 3. Notification Service — Design Document

## Requirements

Accept email/SMS/push notification requests, validate them, enqueue asynchronously, process in workers, retry transient errors, and track status/attempts in a production extension.

Non-functional goals: durable acceptance, horizontal worker scaling, backpressure, provider timeouts, idempotency, secure handling of recipient/message data.

## API

`POST /api/v1/notifications` validates the payload, publishes a persistent message to a durable RabbitMQ queue, and returns 202 Accepted with a notification ID. 202 means queued/accepted, not delivered.

## Architecture

Client → load balancer → notification API → RabbitMQ durable queue → worker fleet → provider adapter → provider.

Workers ACK only after successful processing. Failures should use bounded retries with exponential backoff and jitter, then a dead-letter queue (DLQ). The demo worker logs a simulated delivery; it does not send real email/SMS/push and its simple requeue behavior is not a production retry policy.

## Delivery semantics

At-least-once processing can produce duplicates. Use notification ID as an idempotency key and persist delivery state before retry-sensitive side effects. Exactly-once delivery across an external provider boundary is generally not guaranteed. Do not retry permanent errors (invalid recipient) indefinitely.

## Capacity example

Assume 5 million notifications/day:
- Average = 5,000,000 / 86,400 ≈ 57.9 notifications/s.
- 10× peak factor → approximately 579/s.
- 2 KB average payload → about 10 GB/day before metadata, replication, and broker overhead.
- At 250 ms sequential processing time, one worker handles about 4/s.
- Peak concurrency required ≈ 579 / 4 = 145 processing slots before headroom.

Provider quotas, retries, and burst patterns influence actual sizing.

## Scaling and reliability

Scale workers based on queue depth and oldest-message age. Use prefetch limits, separate queues by channel/priority, provider rate limits, circuit breakers, and DLQ monitoring. Use a transactional outbox if enqueue must be atomic with a business DB transaction. Monitor publish failures, queue age, retries, DLQ size, provider latency, and delivery results.

## Trade-offs

Synchronous delivery is simpler but couples API latency/availability to providers. Queues decouple producers and workers and absorb bursts, but add delay and operational complexity. At-least-once is practical but requires idempotency. Multiple regions need clear routing/ownership to prevent duplicate sends.
