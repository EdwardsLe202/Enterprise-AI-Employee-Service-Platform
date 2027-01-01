# 0005 · Private Markdown originals and publication jobs

**Adopted January 1, 2027** · [Plan 05](../plans/05-policy-publishing.md) · [Database design](../specs/05-database-design.md) · [Indexing](../plans/06-policy-indexing.md)

[ADR 0006](0006-minio-originals.md) supersedes the storage location for new originals. Existing inline Markdown and the publication rules below remain supported.

## Context

The HR workspace needs an original for preview and later parsing. An interrupted upload must leave no partial revision. A reader must lose access on revocation even when the worker is offline.

## Decision

For the Markdown prototype, keep originals of up to 512 KiB in a private PostgreSQL bytea table. An immutable file key and a server-computed SHA-256 bind each revision to its bytes. Keep review evidence separate from employee responses. Treat Markdown as untrusted text. The API provides no public object URL.

Serialize writers by locking the parent document. Save the publication decision, administrative version, audit, outbox event and pending index or removal job in the same transaction. A replacement revokes the entire selected prior revision immediately. For scheduled changes, use adjacent effective periods. Every reader query checks approval, tenant, office, audience and date directly in PostgreSQL. Each FAQ cites exactly one revision and clause and inherits that scope.

## Consequences

Transactions cover both files and metadata. Database backups will include originals, so storage, backup size and retention need monitoring. Review private object storage and upload scanning before adding larger files or richer formats. A future worker must recheck approval before indexing a queued revision. A pending job alone cannot confer access.

The [migration](../../services/api/migrations/versions/009_documents.py) and [API](../../services/api/app/modules/documents/router.py) are implemented. Parsing, embeddings and worker execution remain planned.
