# OMERTA

OMERTA is a passive OSINT collection engine from The OSINT Vault. It accepts a username, email address, phone number, domain, or IP address and returns structured findings from public network metadata.

## Current implementation

- **Username:** checks a maintained set of public profile URL patterns concurrently. HTTP results are labelled as reachable, not found, restricted/rate-limited, or unavailable.
- **Domain:** normalizes the domain, resolves A/AAAA records through the system resolver, and requests public RDAP registration data.
- **IP address:** validates IPv4/IPv6, performs reverse DNS, and requests public RDAP allocation data.
- **Email:** validates address shape and checks the domain's DNS resolution and RDAP data. It does not attempt mailbox login or breach searches.
- **Phone:** validates international E.164 format and returns the normalized number. It does not perform subscriber lookup or location tracking.
- **Pivot output:** lists observed profile URLs, resolved IP addresses, and reverse-DNS hostnames. It does not infer that two records identify the same person.

The current username catalog contains 10 profile patterns. OMERTA does not claim 698-platform coverage, 30 integrated data sources, or 80+ search endpoints.

## Requirements

Python 3.10 or later. The investigation engine uses the Python standard library and requires no third-party packages.

## Run

From the repository root:

```sh
PYTHONPATH=src python -m omerta.cli sample_username
PYTHONPATH=src python -m omerta.cli example.com --type domain
PYTHONPATH=src python -m omerta.cli analyst@example.com --type email
PYTHONPATH=src python -m omerta.cli 8.8.8.8 --type ip_address --pivots
PYTHONPATH=src python -m omerta.cli +14155552671 --type phone
```

## Test

```sh
PYTHONPATH=src python -m unittest discover -s tests -p 'test_*.py' -v
python scripts/validate_repo.py --root .
```

## Collection and interpretation limits

OMERTA performs passive public-source checks. It does not bypass authentication, evade access controls, scrape private content, access breached datasets, or identify a person from a matching username. A reachable URL is an investigative lead, not identity verification. Remote services may rate-limit or block automated requests; those results are reported as restricted or unavailable rather than treated as confirmed absence.

## Security and responsible use

Use OMERTA only for lawful, authorized research. Do not use its outputs to harass, stalk, discriminate against, or unlawfully profile people. Treat collected data as unverified until independently corroborated. Do not submit credentials, private investigative records, or sensitive personal information to public issues.

## Contributing

Focused contributions are welcome. Open an issue before submitting a substantial change. See [CONTRIBUTING.md](CONTRIBUTING.md) and [SECURITY.md](SECURITY.md).
