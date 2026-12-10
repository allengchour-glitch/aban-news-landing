import logging
from decimal import Decimal

import pytest
from pydantic import ValidationError

from luxestyle_growth.config import Settings, delivery_window
from luxestyle_growth.logging_setup import SafeFormatter, get_logger
from luxestyle_growth.safety import (
    PROTECTED_TAGS,
    ApplyGate,
    SafetyError,
    assert_tags_unchanged,
    require_operation,
)


def test_dry_run_is_default_and_the_limit_is_for_the_whole_run() -> None:
    with pytest.raises(SafetyError, match="--apply"):
        ApplyGate().authorize(1)
    ApplyGate(apply=True).authorize(250)
    ApplyGate(apply=True, maximum=251).authorize(251)
    for n in [-1, 251]:
        with pytest.raises(SafetyError):
            ApplyGate(apply=True).authorize(n)
    with pytest.raises(SafetyError):
        ApplyGate(maximum=0)


@pytest.mark.parametrize("tag", sorted(PROTECTED_TAGS))
def test_protected_tags_must_survive_in_their_original_form(tag: str) -> None:
    assert_tags_unchanged([tag, "alt"], ["neu", tag])
    for before, after in [([tag], []), ([], [tag]), ([tag], [tag.upper()])]:
        with pytest.raises(SafetyError):
            assert_tags_unchanged(before, after)


@pytest.mark.parametrize(
    "name",
    [
        "campaignCreate", "campaignEnable", "campaignBudgetUpdate", "budgetTopUp",
        "productDelete", "fileDelete", "flowSend", "draftOrderComplete", "publishPost",
        "mutation { productDelete(input: {}) { userErrors { message } } }",
        "", "shop_identity\nbudgetTopUp",
    ],
)
def test_only_fixed_operations_pass(name: str) -> None:
    with pytest.raises(SafetyError):
        require_operation(name)


def test_known_operation_names_pass() -> None:
    for name in ["shop_identity", "bulk_products", "bulk_orders", "bulk_status"]:
        require_operation(name)


def test_market_configuration(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv("MIN_MARGE", raising=False)
    assert Settings.from_env().min_marge == 0
    monkeypatch.setenv("MIN_MARGE", "0.22")
    assert Settings.from_env().min_marge == Decimal("0.22")
    for value in ["1", "-1", "nan", "sensitive-input"]:
        monkeypatch.setenv("MIN_MARGE", value)
        with pytest.raises(ValueError, match="MIN_MARGE") as error:
            Settings.from_env()
        assert value != "sensitive-input" or value not in str(error.value)
    with pytest.raises(ValidationError):
        Settings.model_validate({"countries": ["CH", "DE"]})
    with pytest.raises(ValidationError):
        Settings.model_validate({"domain": "example.invalid"})
    assert delivery_window("CH", True) == "1–2 Werktage"
    assert delivery_window("CH", False) == "7–20 Werktage"
    assert delivery_window("LI", True) == delivery_window("LI", False) == "15–45 Tage"
    with pytest.raises(ValueError):
        delivery_window("DE", False)


def test_only_known_events_reach_logs(capsys: pytest.CaptureFixture[str]) -> None:
    logger = get_logger()
    assert logger is get_logger()
    assert not logger.propagate
    assert all(not isinstance(h, logging.FileHandler) for h in logger.handlers)
    logger.info("start")
    logger.error("test@example.invalid %s", "Geheimpraefix")
    try:
        raise RuntimeError("Privatstrasse 17, Mustername")
    except RuntimeError:
        logger.exception("fehler", stack_info=True)
    assert capsys.readouterr().err.splitlines() == ["start", "[maskiert]", "fehler"]
    assert isinstance(logger.handlers[0].formatter, SafeFormatter)
