# OMERTA

OMERTA is an investigative search project from The OSINT Vault.

## Repository status

This repository contains project governance, CI configuration, tests, and repository validation. It does not contain the implementation of the hosted OMERTA search service. The service and this repository must not be treated as interchangeable.

The Python prototype in the separate `theosintvault-content` repository is limited: its username sweep uses a small hard-coded set of profile URL templates. Email, phone, and domain handlers do not perform lookups, and the pivot-chain method does not build relationships. It does not support the previously advertised coverage of 698 platforms, 30 data sources, or 80+ search endpoints.

For the current public product, visit [OMERTA](https://theosintvault.io/omerta). Product capabilities should be judged from the live service, not inferred from this repository's validation scripts.

## Repository checks

Requirements: Python 3.10+

Run the repository checks:

```sh
python scripts/validate_repo.py --root .
python -m unittest discover -s tests -p 'test_*.py'
```

The validator checks required repository files and relative Markdown links. It does not validate investigative searches or external data sources.

## Contributing

Focused contributions are welcome. Open an issue to discuss a change before submitting a substantial pull request. Do not include private investigative material, credentials, or personal records in issues.

## Security

Do not report security vulnerabilities in public issues. Follow the instructions in [SECURITY.md](SECURITY.md).

## License

Review [LICENSE-CHOICE.md](LICENSE-CHOICE.md) for the current licensing status before redistributing or reusing this repository.
