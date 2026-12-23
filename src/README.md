# Source

The `omerta` package contains the passive OSINT collection engine and command-line interface.

Run from the repository root with:

```sh
PYTHONPATH=src python -m omerta.cli <identifier> [--type username|email|phone|domain|ip_address] [--pivots]
```

The engine uses only the Python standard library. See the root README for collection scope and limitations.
