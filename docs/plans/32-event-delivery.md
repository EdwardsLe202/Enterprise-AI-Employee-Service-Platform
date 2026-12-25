# Publish changes to Kafka

[Phase 4 · Data and reporting](README.md#data) · [Week 11](../specs/07-implementation-plan.md#week-11) · Estimated time · 8 hours

**Deliverable** · A PostgreSQL-to-Kafka pipeline and a replayable raw event store.

**Prerequisites** · [Define the event contract](31-event-contract.md)

**Suggested locations** · `infra/streaming/` · `data-platform/ingestion/`

## Implementation steps

- [ ] Add a separate Kafka and Debezium configuration. Read only committed outbox rows. Partition by tenant and object to preserve order.
- [ ] Persist raw events, offsets and deduplication markers. Acknowledge only after durable writes.
- [ ] Stop and resume between write and acknowledgment. Compare unique stored events with PostgreSQL.

## Acceptance criteria

- [ ] Stop the connector, create a ticket and restart. Ticket creation must work during the outage and replay must leave the original ticket count unchanged.

**References** · [Queue counting rules](../specs/02-prd.md#reports) · [Database design](../specs/05-database-design.md) · [Project structure](../specs/08-project-structure.md)

**Next** · [Count queued tickets with Flink](33-queue-stream.md)
