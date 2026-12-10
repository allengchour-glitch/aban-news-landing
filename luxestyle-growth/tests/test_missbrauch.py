import pytest

from luxestyle_growth.kanaele.missbrauch import referral_allowed


@pytest.mark.parametrize(
    ("first", "second", "street", "other"),
    [
        ("alex@example.invalid", " ALEX+test@Example.invalid ", "Weg 4", "Weg 9"),
        ("mus.ter+shop@gmail.com", "muster@googlemail.com", "Weg 4", "Hof 9"),
        (
            "a@example.invalid",
            "b@example.invalid",
            "Müllerstr. 5, 8000 Zürich, Schweiz",
            "Muellerstrasse 5, 8000 Zuerich",
        ),
        ("a@example.invalid", "b@example.invalid", "Rue du Pré 4", "Rue du Pre 4"),
        ("a@example.invalid", "b@example.invalid", None, "Hof 9"),
        ("ungueltig", "b@example.invalid", "Weg 4", "Hof 9"),
        ("a@example.invalid", "b@example.invalid", "?", "Hof 9"),
    ],
)
def test_doppelter_oder_unbelegter_kontakt(first, second, street, other):
    assert not referral_allowed(first, second, street, other)


def test_zwei_verschiedene_haushalte():
    assert referral_allowed(
        "a@example.invalid", "b@example.invalid", "Beispielweg 4", "Beispielweg 9"
    )
