"""Gemeinsame Laufoptionen der CLI."""
from dataclasses import dataclass
from pathlib import Path

import typer

from .config import Settings
from .safety import ApplyGate


@dataclass(frozen=True)
class Options:
    root: Path
    data: Path | None
    gate: ApplyGate
    settings: Settings


def options(ctx: typer.Context) -> Options:
    value = ctx.find_root().obj
    if not isinstance(value, Options):
        raise TypeError("Laufoptionen fehlen.")
    return value
