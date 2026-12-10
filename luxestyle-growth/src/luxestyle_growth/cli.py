"""Einstieg für die lokale Planung und alle Kanalbefehle."""
import asyncio
import sys
from pathlib import Path
from typing import Annotated

import httpx
import typer
from rich.console import Console

from .analyse.cli import app as analyse_app
from .analyse.experimente import app as experiment_app
from .berichte import app as bericht_app
from .config import Settings
from .kanaele.anzeigen_entwuerfe import app as anzeigen_app
from .kanaele.bewertungen import app as bewertungen_app
from .kanaele.email_flows import app as email_app
from .kanaele.empfehlung import app as empfehlung_app
from .kanaele.feeds import app as feeds_app
from .kanaele.lokal import app as lokal_app
from .kanaele.outreach import app as outreach_app
from .kanaele.seo_inhalte import app as seo_app
from .kanaele.social import app as social_app
from .runtime import Options
from .safety import ApplyGate
from .shopify.client import ShopifyClient
from .undo_cli import app as undo_app

app = typer.Typer(no_args_is_help=True, add_completion=False, pretty_exceptions_enable=False)

app.add_typer(undo_app, name="undo")
app.add_typer(analyse_app, name="analyse")
app.add_typer(seo_app, name="seo")
app.add_typer(feeds_app, name="feeds")
app.add_typer(email_app, name="email")
app.add_typer(social_app, name="social")
app.add_typer(empfehlung_app, name="empfehlung")
app.add_typer(bewertungen_app, name="bewertungen")
app.add_typer(outreach_app, name="outreach")
app.add_typer(lokal_app, name="lokal")
app.add_typer(anzeigen_app, name="anzeigen")
app.add_typer(experiment_app, name="experiment")
app.add_typer(bericht_app, name="bericht")

@app.callback()
def configure(
    ctx: typer.Context,
    apply: Annotated[bool, typer.Option("--apply", help="Plan lokal ausführen.")] = False,
    maximum: Annotated[int, typer.Option("--max", min=1)] = 250,
    root: Annotated[Path, typer.Option("--arbeitsordner")] = Path("."),
    data: Annotated[Path | None, typer.Option("--daten", help="Lokale Datenquelle.")] = None,
) -> None:
    ctx.obj = Options(root, data, ApplyGate(apply, maximum), Settings.from_env())


@app.command()
def ping() -> None:
    """Shopidentität und Clientvertrag offline prüfen."""
    def fixture(request: httpx.Request) -> httpx.Response:
        return httpx.Response(200, json={
            "data": {"shop": {"primaryDomain": {"host": "luxestyle.ch"}, "currencyCode": "CHF"}}
        })

    async def check() -> str:
        async with ShopifyClient("luxestyle-ch.myshopify.com", "fixture",
                                 transport=httpx.MockTransport(fixture)) as client:
            identity = await client.ping()
            return f"Fixture · {identity.domain} · {identity.currency}"

    Console(highlight=False).print(asyncio.run(check()))


def global_options(args: list[str]) -> list[str]:
    """Globale Optionen auch hinter Unterbefehlen akzeptieren."""
    leading: list[str] = []
    remaining: list[str] = []
    iterator = iter(args)
    for argument in iterator:
        if argument == "--":
            remaining.extend([argument, *iterator])
            break
        name = argument.split("=", 1)[0]
        if name in {"--max", "--arbeitsordner", "--daten"}:
            leading.append(argument)
            if "=" not in argument:
                value = next(iterator, None)
                if value is not None:
                    leading.append(value)
        elif argument == "--apply":
            leading.append(argument)
        else:
            remaining.append(argument)
    return leading + remaining


def main() -> None:
    try:
        app(args=global_options(sys.argv[1:]))
    except (ValueError, OSError) as exc:
        # Fehler von Fremdbibliotheken können private Eingaben oder Pfade enthalten.
        typer.echo(f"Vorgang abgebrochen ({type(exc).__name__}). Eingaben und Zustand prüfen.",
                   err=True)
        raise SystemExit(1) from None


if __name__ == "__main__":
    main()
