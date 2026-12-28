
# Contributing to GHOSTWIRE

Contributions, bug reports, and technical feedback are welcome, don't hesitate!

## Development setup

Fork and clone the repository, create a Python virtual environment,
and install the development dependencies:

```bash
python -m pip install -e ".[dev]"
```

## Development guidelines

- Keep changes focused and reviewable.
- Follow the existing application architecture.
- Use descriptive names and type annotations where appropriate.
- Keep network processing separate from the user interface.
- Avoid blocking the main application thread.
- Handle errors explicitly.
- Include meaningful tests for new functionality.
- Document platform-specific requirements and limitations.

## Validation

Before submitting a pull request, run:

```bash
python -m ruff check .
python -m ruff format --check .
python -m pytest -v
```

## Commit messages

Use concise messages describing the purpose of each change.

Examples:

- add network interface enumeration
- fix capture worker shutdown
- implement DNS packet decoding
- document Linux capture requirements

## Reporting issues

Include the following when applicable:

- Operating system
- Python version
- GHOSTWIRE version or commit
- Steps to reproduce
- Expected behavior
- Actual behavior
- Relevant sanitized logs

Do not submit private packet captures, credentials, or sensitive
network information.

## Security

Perform all testing in authorized environments.

Avoid publicly disclosing sensitive vulnerability details before
maintainers have had an opportunity to investigate.
