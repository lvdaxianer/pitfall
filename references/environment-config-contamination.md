# Environment Configuration Contamination

## Symptom

Tests write to production services, production silently falls back to development defaults, a deployment points at the wrong database/bucket, or secrets are committed in configuration. The code may be correct while the running environment is unsafe.

## Root cause

Environment selection is implicit, configuration keys drift between profiles, required values have unsafe defaults, or integration endpoints and credentials are not isolated by environment.

## Wrong pattern

```text
endpoint = configuredEndpoint or "http://localhost:8080"
password = configuredPassword or "dev-password"
```

Silent fallback hides an invalid production deployment and can send data to the wrong system.

## Correct solution

Separate development, test, staging, and production configuration. Make the active environment visible at startup. Fail fast when required production settings or secrets are missing. Inject secrets through a secret manager or deployment environment, never source control. Keep databases, queues, buckets, payment, email, webhook, and external API endpoints isolated and explicitly named.

## When consistency may be relaxed

Non-critical local defaults can improve developer experience only when they are impossible to activate in production accidentally. Security, data destination, and credential configuration must fail closed.

## Verification

- Startup tests fail when required production configuration is absent.
- Test configuration cannot reach production endpoints or credentials.
- Profile/configuration keys remain structurally consistent.
- Secret scanning and repository review find no credentials.
- Deployment logs identify the active environment without revealing secrets.

## Example

A production service refuses to start without its database URL and secret reference. It never substitutes a localhost URL or development password, while the test profile points only to test infrastructure.

## Related pitfalls

- `unstable-error-contract.md`
- `authorization-scope-leak.md`
