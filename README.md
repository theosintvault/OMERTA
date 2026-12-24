# OMERTA

OMERTA takes a username, email address, phone number, domain, or IP address and checks public information related to that input.

## What it checks

A username is checked against 10 public profile URL patterns. Results are marked reachable, not found, restricted, or unavailable.

A domain is normalized, resolved through the system DNS resolver, and checked against public RDAP registration data. An IP address is validated, reverse-resolved, and checked against RDAP.

An email address is checked for valid format. OMERTA then checks the domain's DNS and registration data. It does not log in to mailboxes or search breach databases.

A phone number is checked for E.164 format and normalized. OMERTA does not look up subscribers or track phone locations.

Pivot output contains profile URLs, resolved IP addresses, and reverse-DNS hostnames observed during the checks. It does not claim that separate results belong to the same person.

## Run

Python 3.10 or later. No third-party packages are required.

```sh
PYTHONPATH=src python -m omerta.cli sample_username
PYTHONPATH=src python -m omerta.cli example.com --type domain
PYTHONPATH=src python -m omerta.cli analyst@example.com --type email
PYTHONPATH=src python -m omerta.cli 8.8.8.8 --type ip_address --pivots
PYTHONPATH=src python -m omerta.cli +14155552671 --type phone
```

## Tests

```sh
PYTHONPATH=src python -m unittest discover -s tests -p 'test_*.py' -v
python scripts/validate_repo.py --root .
```

OMERTA makes passive public-source requests. It does not bypass logins or access controls, scrape private pages, or search breached data. A profile URL that responds is a lead to review, not proof of identity. Remote sites may block or limit requests, so a restricted or unavailable response is not the same as a confirmed absence.

Use it for lawful research. Do not put credentials, private case records, or sensitive personal information in public issues.

See [CONTRIBUTING.md](CONTRIBUTING.md) and [SECURITY.md](SECURITY.md) before submitting changes or reporting a vulnerability.
