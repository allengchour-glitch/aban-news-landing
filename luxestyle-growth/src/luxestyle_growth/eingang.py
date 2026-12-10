"""Geprüften Datenstand für den jeweiligen Befehl lesen."""
import typer

from .daten import Snapshot, load_snapshot
from .runtime import options


def snapshot(ctx: typer.Context) -> Snapshot:
    return load_snapshot(options(ctx).data)
