"""Systemtest der öffentlichen CLI mit globalen Optionen und leerem Arbeitsordner."""

import ast
import re
from pathlib import Path

from typer.testing import CliRunner

import luxestyle_growth
from luxestyle_growth.cli import app, global_options
from luxestyle_growth.shopify.queries import allowed_operation


def test_all_draft_channels_are_side_effect_free_in_default_mode(tmp_path: Path) -> None:
    runner = CliRunner()
    commands = [
        "ping",
        "analyse angebot",
        "analyse attribution",
        "seo keywords",
        "seo inhalte --anzahl 10",
        "seo sitemap-check",
        "feeds bauen --ziel alle",
        "feeds validieren",
        "email plan",
        "social planen --tage 30",
        "empfehlung entwurf",
        "bewertungen planen",
        "outreach liste",
        "lokal",
        "anzeigen entwurf --kanal meta",
        "bericht woechentlich",
        "undo list",
    ]
    for command in commands:
        result = runner.invoke(
            app, global_options([*command.split(), "--arbeitsordner", str(tmp_path)])
        )
        assert result.exit_code == 0, (command, result.exception)
        assert not list(tmp_path.iterdir()), command


def test_only_the_shopify_adapter_has_an_outbound_transport() -> None:
    package = Path(luxestyle_growth.__file__).parent
    transports = {
        "httpx",
        "httpcore",
        "requests",
        "aiohttp",
        "urllib.request",
        "http.client",
        "smtplib",
        "socket",
        "subprocess",
        "klaviyo_api",
        "facebook_business",
        "google.ads",
    }
    for source in package.rglob("*.py"):
        tree = ast.parse(source.read_text())
        modules = []
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                modules.extend(alias.name for alias in node.names)
            if isinstance(node, ast.ImportFrom) and node.module:
                modules.extend(f"{node.module}.{alias.name}" for alias in node.names)
        matches = {
            name
            for name in transports
            if any(mod == name or mod.startswith(name + ".") for mod in modules)
        }
        if source.relative_to(package).as_posix() in {"shopify/client.py", "cli.py"}:
            matches.discard("httpx")
        assert not matches, (source.name, matches)


def test_all_transport_documents_are_fixed_read_queries_or_bulk_exports() -> None:
    for name in ("shop_identity", "bulk_status"):
        assert allowed_operation(name).lstrip().startswith("query ")
    for name in ("bulk_products", "bulk_orders"):
        doc = allowed_operation(name)
        assert re.match(r"^mutation StartBulk \{ bulkOperationRunQuery\(query:", doc)
        assert doc.lower().count("mutation") == 1
        assert not re.search(
            r"delete|budget|campaign|bulkOperationRunMutation|publish|send", doc, re.IGNORECASE
        )
