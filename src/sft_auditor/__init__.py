"""sft-data-auditor: audit LLM SFT training data."""

from . import cli, corrupt, diff, io, models, report_render, rules

__version__ = "0.1.0"
__all__ = ["cli", "corrupt", "diff", "io", "models", "report_render", "rules"]
