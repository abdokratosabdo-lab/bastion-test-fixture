# vulnerable-notes

A deliberately vulnerable Flask notes/task app, built as a **test fixture for scanning tools**
(Bastion, Semgrep, Bandit, pip-audit, Checkov, Kubescape, gitleaks, etc.).

**Do not deploy this anywhere reachable. Do not reuse any code, secret, or pattern here.**
Every credential in this repo is fake but formatted to look real, specifically so
secret-scanners have something realistic to catch.

## Why it's shaped this way

This isn't just "a pile of bugs." It's built to exercise the specific things a
validating scanner needs to get right, not just a pattern-matching one:

- **True positives that are actually reachable** — SQLi, command injection, SSRF, SSTI,
  insecure deserialization, path traversal, IDOR — all wired into routes that a real
  user hits. A scanner that validates by exploitation should be able to prove these.
- **A "critical" that is never reachable** (`utils/legacy.py`) — dead code with a
  textbook `eval()` sink that nothing imports or calls. A CVSS-sorted scanner ranks
  this above everything else. An accessibility-aware one should rank it below the
  reachable moderates, or drop it from the active queue entirely.
- **A genuine false positive** (`utils/random_utils.py`) — uses `random.random()`
  in a way that trips naive "insecure randomness" rules, but the value is only ever
  used to pick a display color, never for anything security-relevant.
- **Vulnerable dependencies** pinned in `requirements.txt` with real historical CVEs,
  for SCA / pip-audit style checks.
- **Hardcoded secrets** in `.env`, `config.py`, and `docker-compose.yml`, for
  gitleaks/trufflehog-style checks.
- **IaC misconfiguration** in `infra/` (Terraform + Kubernetes) for Checkov/Kubescape.
- **A Dockerfile** that runs as root, uses a floating base tag, and bakes in a secret.

## Layout

| Path | What's in it |
|---|---|
| `app.py` | Flask app factory, route registration, debug mode on |
| `config.py` | Hardcoded `SECRET_KEY`, weak session config |
| `models.py` | SQLAlchemy models + a raw-SQL string-concat query |
| `routes/auth.py` | MD5 password hashing, hardcoded JWT secret, `alg: none` acceptance |
| `routes/admin.py` | IDOR (no ownership check), missing authz on admin actions |
| `routes/files.py` | Path traversal on file read, unrestricted file upload |
| `routes/api.py` | SSRF, OS command injection, SSTI, insecure `pickle` deserialization |
| `utils/crypto_utils.py` | MD5/DES-style "encryption", predictable token generation |
| `utils/random_utils.py` | **False positive** — insecure RNG, but non-security use |
| `utils/legacy.py` | **Unreachable critical** — dead code, never imported |
| `templates/profile.html` | Reflected/stored XSS via `|safe` |
| `Dockerfile` | root user, `python:3.9` floating tag, `ARG`-baked secret |
| `docker-compose.yml` | privileged container, hardcoded DB creds, port 0.0.0.0 exposure |
| `infra/main.tf` | open security group (0.0.0.0/0:22), public S3 bucket, unencrypted RDS |
| `infra/k8s-deployment.yaml` | `privileged: true`, `hostNetwork`, plaintext secret env vars |
| `.env` | committed fake secrets (AWS keys, DB password, JWT secret) |

## Running it (optional — only if you want to exercise it, not just scan it)

```bash
python -m venv venv && source venv/bin/activate
pip install -r requirements.txt
python app.py
```

Runs on `http://127.0.0.1:5000` with `debug=True`. Keep it off any shared network.
