# Security Design

This project treats access control as part of retrieval, not as a UI-only concern.

## Identity

Demo identities include role, department, groups, region, and clearance. A real deployment should replace this with OIDC/JWT validation and service-to-service identity.

## Authorization

The policy engine combines:

- RBAC through `role`.
- ABAC through region and clearance.
- Group filtering through `allowed_groups`.
- Document metadata filtering through classification and active status.

Restricted chunks are filtered before reranking and answer generation. The reranker and generator never receive unauthorized content.

## Guardrails

Prompt-injection patterns are detected in user input and retrieved chunks. Retrieved documents are treated as untrusted data, and hostile instructions inside documents are excluded from generated evidence.

## Audit

Each query creates a trace with stage timings and audit notes. When ACL filtering removes candidates, the trace records the count but avoids exposing restricted content in the user response.

## Threat model

| Threat | Control |
| --- | --- |
| Unauthorized retrieval | Metadata filters before reranking |
| Prompt injection in query | Unsafe intent detection and refusal |
| Prompt injection in documents | Retrieved content scanning |
| PII leakage | Output redaction hooks |
| Silent policy bypass | Trace and audit events |
| Stale documents | `is_active` and version metadata |
