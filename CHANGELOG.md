# Changelog

All notable changes to this project are documented in this file.

## [Unreleased]

### Added
- Passive OSINT engine for public username profile checks, domain DNS/RDAP, IP reverse DNS/RDAP, email-domain checks, and E.164 phone-format validation
- JSON output and transparent pivot listing based only on observed values
- Automated tests for investigation inputs, collection results, and pivot output

### Changed
- README now documents implemented capabilities and their limits instead of describing the repository as foundation-only
- CI now runs the investigation-engine tests alongside repository validation
