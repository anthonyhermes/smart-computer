from hermes_local.securite.privacy import detect_pii, redact_pii, is_confidential


def test_detect_email_iban_siret_telephone():
    texte = (
        "Contact: jean.dupont@example.com, tel 06 12 34 56 78, "
        "IBAN FR76 3000 6000 0112 3456 7890 189, SIRET 123 456 789 00021"
    )
    types = {f["type"] for f in detect_pii(texte)}
    assert {"email", "telephone", "iban", "siret"} <= types


def test_findings_never_contain_raw_pii():
    findings = detect_pii("mail : a.b@example.com")
    assert findings
    assert all("a.b@example.com" not in str(f["valeur_masquee"]) for f in findings)


def test_redact_pii_removes_values():
    texte = "tel 06 12 34 56 78 ou jean.dupont@example.com"
    redacte = redact_pii(texte)
    assert "06 12 34 56 78" not in redacte
    assert "jean.dupont@example.com" not in redacte


def test_is_confidential():
    assert is_confidential("contrat_confidentiel.pdf")
    assert is_confidential("notes_privees.enc")
    assert not is_confidential("rapport_public.pdf")
