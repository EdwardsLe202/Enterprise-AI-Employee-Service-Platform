# Build chat and citations

[UI track](../README.md#ui) · [Frontend architecture](../../specs/09-frontend-architecture.md) · [Answer in Vietnamese with citations](../08-grounded-answers.md)

**Prerequisites** · [Show navigation by role and session](05-role-based-navigation.md) and [Restrict search results by access rights](../07-policy-access.md)

**Deliverable** · A Q&A page showing separate intents, sources and next steps when data is missing.

**Locations** · `apps/portal/src/app/(workspace)/chat/` · `apps/portal/src/features/chat/`

## Tasks

- [ ] Build input, message area, send button and pending state. Support line breaks and Vietnamese input methods. Block repeated submissions and keep temporary history in the current session.
- [ ] Use responses matching the [`POST /chat/turns` contract](../../specs/06-api-specification.md#questions). Connect the live API during grounded Q&A. Show each part with its correct title, revision, section and link. Mock multi-intent questions until intent splitting is connected.
- [ ] Refetch sources through the API when opened. Remove revoked content. Preserve verified parts if one source is missing. Never create tickets automatically or simulate saved results.

## Acceptance criteria

- [ ] On mobile, test two sources, a revoked source and a network outage. Users must still read valid parts and retry without duplication.
- [ ] Record results in the chat tests. Add streaming only after the API contract supports it.

**Next** · [Answer in Vietnamese with citations](../08-grounded-answers.md)
