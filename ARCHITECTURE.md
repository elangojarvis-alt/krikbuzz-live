# Krikbuzz Live architecture

```mermaid
flowchart TD
  Browser -->|Bearer POST and public GET| API
  Timer -->|every 2.5 seconds| Scorer
  API -->|admin only| Scorer
  API --> SQLite
  Scorer -->|atomic delivery and settlement| SQLite
  SQLite -->|ordered replay| Socket
  Scorer -->|after commit| Queues
  Queues --> Socket
  Socket --> Browser
  Scorer -->|background task| Narrator
  Narrator --> Queues
  Narrator --> SQLite
```

## Data model

One demo stream. Users have unique email, salt, scrypt hash and role. Sessions map a SHA-256 token digest to a user and 24-hour expiry. Chat stores author, message and timestamp. Picks use (user, innings, over) as primary key. Null points mean pending. Balls use a strictly increasing integer sequence and JSON snapshot including the strike pair, batting runs, score and over accumulator. Snapshot duplication simplifies recovery at the cost of disk space. Innings numbers never reset across matches on the same database.

## Walkthrough

1. A returning browser supplies its last sequence. The handler registers a bounded queue and reads the high-water mark without yielding. It sends stored rows in ascending order up to that mark, then drains live events. Each socket has its own writer. A slow client that fills its queue is disconnected for replay. REST and socket share the same ball records.
2. A delivery increments runs for extras but only legal balls advance the over. Wides and no-balls count toward the prediction total. Predictions target the next over until its first delivery, including an illegal delivery. Settlement and the ball commit together. A unique key blocks duplicate votes. The two adjacent bands earn 3 points when the middle bucket wins.
3. The model chooses a label. Server code computes all answer values from a single snapshot and ignores labels outside the allowlist. A bad classification can still select an irrelevant fact. Commentary starts with a template, then a separate task selects a grounded variation. Provider failure leaves deterministic templates, intent patterns and a limited abuse filter. This filter misses contextual abuse.
4. At 100,000 fans per-ball serialization, socket buffers, file descriptors and replay traffic put pressure on one event loop. Serialize once, partition gateways, publish committed sequence IDs via Redis, recover gaps from a durable log, and move state to Postgres with one fenced scorer per match. Add shared rate limits, retention, batched replay and load tests before scaling. Running multiple copies of this simulator would fork the stream.
