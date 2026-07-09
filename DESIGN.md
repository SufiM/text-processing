# Design Notes

## 1. Scaling to 1 Million Jobs/Day (~11.5 jobs/sec average, likely bursty)

### Problems
- **In-process `asyncio.Queue` is not durable**: if the process crashes, all queued/in-flight jobs are lost.
- **SQLite** cannot handle concurrent writes at this scale — write lock contention becomes a bottleneck.
- **Single instance limit**: one process with a fixed worker pool can't scale horizontally since the queue lives in memory.
- **No backpressure visibility**: clients get a generic 503 in extreme cases but there's no monitoring/alerting.
- **No retry/dead-letter handling** for permanently failing jobs.

### Changes I would make
- Replace the in-memory queue with a **durable, external broker** (Redis Streams, RabbitMQ, or Kafka — even though disallowed for this exercise, this is the correct real-world answer).
- Move to **PostgreSQL** with proper indexing (`status`, `created_at`) and connection pooling.
- Separate **API service** and **worker service** into independent deployable units so each can scale independently.
- Add **idempotency keys** to avoid duplicate job creation on client retries.
- Introduce **rate limiting** per user/API key.
- Add **observability**: structured logs shipped to a log aggregator, metrics (queue depth, processing latency, error rate) via Prometheus, alerting on SLA breaches.
- Partition/shard job storage if a single DB becomes a bottleneck (e.g., by date or tenant).

## 2. If Each Job Takes ~30 Seconds

### Architecture changes
- **Increase worker concurrency carefully** — with only `asyncio`, workers share the same event loop, so long CPU-bound work would block everything. If processing is CPU-bound, move it to a **process pool** (`concurrent.futures.ProcessPoolExecutor`) instead of pure async, so the event loop stays responsive for API requests.
- If I/O-bound (e.g., calling an external NLP API), pure async workers are fine, but I would tune concurrency to match downstream service limits.
- Add **job timeouts** and cancellation logic — a stuck job shouldn't hold a worker slot forever.
- Add **progress reporting** (e.g., `status: "processing", progress: 0.4`) so clients get better feedback for long-running jobs.
- Consider **chunking** large texts and processing in parallel sub-tasks, then aggregating results.
- Increase `GET /jobs/{id}` polling guidance or add **webhooks/callbacks** so clients aren't forced to poll for 30 seconds.

## 3. Multiple Instances of the Service

### Problem
The current design keeps the job queue **in-memory per process**. With multiple instances:
- Each instance has its own isolated queue — a job created via instance A won't be picked up by instance B's workers.
- Job state is fine to share via the DB (already externalized), but **dispatch** is not shared.

### Solution
- **Externalize the queue** entirely (this is exactly why real systems use Redis/RabbitMQ/Kafka — removing this constraint is one of the biggest wins).
- Without an external broker (per this exercise's constraints), a **polling-based dispatcher** pattern can work as an interim solution:
  - Workers query the DB for jobs with `status = 'pending'`, using `SELECT ... FOR UPDATE SKIP LOCKED` (Postgres) to safely claim jobs across multiple instances without double-processing.
  - This turns the DB into a poor-man's queue — acceptable at moderate scale, not ideal at 1M/day.
- **Sticky routing is not needed** — since job state lives in the DB, `GET /jobs/{id}` works correctly regardless of which instance handles the read, as long as all instances point to the same database.
- For true horizontal scale, **decouple API and worker processes** completely:
  - API instances only insert jobs into the DB (or push to broker) and read status.
  - Worker instances pull from the shared queue/broker and update job state.
  - This lets you scale API and worker fleets independently based on load.
