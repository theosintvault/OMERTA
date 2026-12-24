# Contributing to OMERTA

Read the README before changing the engine. Keep changes tied to the current code and supported input types.

## Before opening a pull request

- Branch from `main`.
- Keep the change focused.
- Do not add credentials, private records, or case material.
- Do not add a source or endpoint that has not been checked.
- Update the tests when behavior changes.
- Update the README when supported behavior changes.

Run the checks:

```sh
python scripts/validate_repo.py --root .
python -m unittest discover -s tests -p 'test_*.py'
```

In the pull request, state what changed, why it changed, and which tests you ran. List any part that is still unfinished.

Do not post security vulnerabilities in public issues. Follow [SECURITY.md](SECURITY.md).
