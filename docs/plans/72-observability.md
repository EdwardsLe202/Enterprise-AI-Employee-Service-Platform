# Link alerts to logs

[Phase 7 · Infrastructure, load testing and recovery](README.md#operations) · [Week 25](../specs/07-implementation-plan.md#week-25) · Estimated time · 6 hours

**Deliverable** · A dashboard and a procedure for diagnosing failed requests.

**Prerequisites** · [Display live metrics in the portal](35-queue-dashboard.md) · [Suppress invalid predictions](52-prediction-fallback.md) · [Package each service](66-service-packaging.md)

**Suggested locations** · `infra/observability/` · `packages/ai/src/employee_ai/observability/` · `docs/runbooks/`

## Implementation steps

- [ ] Propagate request IDs from the API to dependencies with OpenTelemetry. Separate technical logs from user content.
- [ ] Publish metrics through Prometheus and Grafana with links to Jaeger and Loki. Alert on incorrect content in test data too.
- [ ] Disrupt the test schedule service. Locate the failing step and check observability tools for private data.

## Acceptance criteria

- [ ] Trigger a schedule service failure. Trace the alert to the failing step without reading login codes or ticket text.

**References** · [Project evidence](../specs/02-prd.md#scoring) · [Architecture](../specs/04-system-architecture.md) · [Backend](../specs/10-backend-architecture.md)

**Next** · [Build load scenarios with Locust](73-service-load.md)
