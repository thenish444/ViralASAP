# Security Policy

## Reporting a Vulnerability

If you discover a security vulnerability (for example, unsafe shell escaping, credential leakage, or dependency issues), please report it privately by opening a GitHub Security Advisory rather than posting exploit details in a public issue.

## Credential Hygiene

- Never commit `.env`, `cookies.txt`, browser session exports, or OAuth tokens.
- Keep all media downloads and temporary renders inside `workspace/`, which is gitignored by default.
