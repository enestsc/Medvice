# Security policy

Medvice is a portfolio project that is not deployed and not actively developed.

## Reporting

Please report vulnerabilities privately through
[GitHub security advisories](https://github.com/enestsc/Medvice/security/advisories/new),
not through public issues. Do not include real health data.

## Before any real use

- There is no user authentication.
- Rate limiting and sessions are in memory and assume a single worker.
- Health data is sent to an external AI provider.
