from luxestyle_growth.kanaele.email_texte import FORMULARE, MAILS, SEGMENTE


def test_editorial_mail_drafts():
    subjects = [s for m in MAILS.values() for s in (m.subject_a, m.subject_b)]
    assert len(subjects) == len(set(subjects)) == 20
    for mail in MAILS.values():
        assert mail.heading and mail.cta and mail.preheader and len(mail.paragraphs) == 2
        assert all(0 < len(s) <= 60 for s in (mail.subject_a, mail.subject_b))
        assert "ß" not in " ".join(mail.paragraphs)


def test_signup_copy_and_segments():
    assert FORMULARE.count("[ ]") == 3
    assert "[x]" not in FORMULARE.lower()
    for text in ("Pop-up", "Footer", "Checkout", "Bestätigungslink", "Double-Opt-in",
                 "Abmeldelink", "freiwillig", "info@luxestyle.ch"):
        assert text in FORMULARE
    for name in ("Interessent", "Erstkäufer", "Stammkunde", "Inaktiv", "CH-Lager-Interessenten"):
        assert name in SEGMENTE
    assert "90 volle Tage" in SEGMENTE
