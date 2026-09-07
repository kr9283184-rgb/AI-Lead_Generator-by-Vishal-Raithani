# Contributing to LeadForge

Thanks for contributing to LeadForge.

## Development workflow

1. Fork or create a feature branch from `main`.
2. Keep changes focused and explain the user-facing impact.
3. Run backend syntax checks and the frontend checks locally before opening a pull request.
4. Update documentation when setup, configuration, API behavior, or architecture changes.
5. Open a pull request with a clear summary, testing notes, and any migration or environment-variable changes.

## Code quality

- Python code should remain compatible with the supported Python version documented in `README.md`.
- Prefer small, testable functions and explicit error handling.
- Never commit secrets, `.env` files, generated data, credentials, or local virtual environments.
- Keep API contracts and frontend types synchronized.

## Pull requests

A good pull request should include:

- What changed and why
- How it was tested
- Screenshots for meaningful UI changes
- Any database migration or configuration notes

## Reporting security issues

Please follow `SECURITY.md` for security-sensitive reports rather than publishing credentials or exploit details in a public issue.