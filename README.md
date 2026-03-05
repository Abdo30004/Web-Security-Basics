# Web Security Basics Workshop

Minimal CTF challenges demonstrating common web vulnerabilities. Each challenge runs in its own Docker container.

> **Warning:** These apps are intentionally vulnerable. Do not expose them on public networks.



## Challenges

| Challenge | Port | Path |
|-----------|------|------|
| XSS — Reflected via query param | 40001 | `./xss` |
| SQL Injection — Login bypass | 40002 | `./sqli` |
| SSTI — Jinja2 (Python) | 40003 | `./ssti/jinja2` |
| SSTI — Pug (Node.js) | 40004 | `./ssti/pug` |

Each challenge has a `/hint` route if you get stuck.

## Setup

Requires **Docker** and **Docker Compose**.

```bash
# Run all challenges
docker compose up --build

# Or run one individually
cd xss
docker compose up --build
```

## Cleanup

```bash
docker compose down --rmi all
```
