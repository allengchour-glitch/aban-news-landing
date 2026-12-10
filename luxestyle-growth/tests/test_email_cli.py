from typer.testing import CliRunner

from luxestyle_growth.cli import app, global_options


def test_email_cli_entwuerfe_bleiben_lokal(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    run = CliRunner()
    preview = run.invoke(app, ["email", "plan"])
    assert preview.exit_code == 0, preview.exception
    assert not list(tmp_path.iterdir())
    result = run.invoke(app, global_options(["email", "plan", "--apply"]))
    assert result.exit_code == 0, result.exception
    mails = list((tmp_path / "email/vorlagen").glob("*.html"))
    assert len(mails) >= 9
    for mail in mails:
        markup = mail.read_text()
        assert "{% unsubscribe_link %}" in markup
        assert "info@luxestyle.ch" in markup and "3123 Belp" in markup
