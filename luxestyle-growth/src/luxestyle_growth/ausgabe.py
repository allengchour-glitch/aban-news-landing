"""Alle Dateien eines Plans gemeinsam prüfen und journalisieren."""
from dataclasses import dataclass, field

import typer

from .runtime import options
from .undo import Journal


@dataclass
class Plan:
    files: dict[str, str]
    count: int
    state: dict[str, str] = field(default_factory=dict)
    expected_state: dict[str, str | None] = field(default_factory=dict)


def publish(ctx: typer.Context, plan: Plan) -> None:
    opts = options(ctx)
    journal = Journal(opts.root)
    count = max(plan.count, len(plan.files) + len(plan.state))
    if opts.gate.apply:
        opts.gate.authorize(count)
        run_id = journal.apply(plan.files, state=plan.state, expected_state=plan.expected_state,
                               count=count, maximum=opts.gate.maximum)
        typer.echo(f"Lokal gespeichert · Lauf {run_id}" if run_id else "Stand bereits aktuell.")
    else:
        typer.echo(f"Trockenlauf · {count} Elemente")
        for line in journal.diff(plan.files, state=plan.state):
            typer.echo(line)
