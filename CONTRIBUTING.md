# Contributing to Viral ASAP

Thank you for helping improve **Viral ASAP**!

## Development Setup

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"
pytest
```

## Guidelines

- Keep PRs focused and well-tested (`pytest` must pass).
- Never commit downloaded videos, renders, cookies, `.env` files, or API keys.
- Any new platform publisher or template must respect platform Terms of Service and require explicit user approval for login/publishing actions.
