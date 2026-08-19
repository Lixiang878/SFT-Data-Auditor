# Contributing to SFT-Data-Auditor

## Setup

```bash
pip install -e ".[dev]"
```

## Style

- `ruff check src tests` must pass.
- Zero core dependencies -- stdlib only for the core library.
- Rules are stateless (except windowed ones like near-duplicate).

## Tests

- `pytest -q` must pass.
- Each new rule needs a positive and a negative test case.

## Scope

This is a data-quality *auditor*, not a data generator or a model trainer.
New rules should detect concrete data-quality issues in SFT samples.
