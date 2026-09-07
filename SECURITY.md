# Security Policy

## Supported versions

Security fixes are targeted at the latest version on the default branch.

## Reporting a vulnerability

Please do not disclose secrets, credentials, personal data, or exploitable details in a public issue. Report security-sensitive problems privately to the repository maintainer through GitHub.

When possible, include:

- A short description of the issue
- Affected component or endpoint
- Reproduction steps that do not expose real credentials or personal data
- Potential impact
- A suggested mitigation, if known

## Secrets

Never commit API keys, SMTP passwords, database passwords, `.env` files, tokens, or generated credentials. Use environment variables and GitHub Actions secrets where appropriate.