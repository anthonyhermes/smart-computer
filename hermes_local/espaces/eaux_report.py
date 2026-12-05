"""Phase 4 — Restitution : rapport HTML/PDF depuis une fiche_calcul (pur Python).

Jinja2 + WeasyPrint restent des domaines futurs pour un rendu PDFMise en page avancée ;
ici : HTML autonome (stdlib), PDF si weasyprint est installé.
"""
import html
import json
from typing import Any, Dict


class ReportError(Exception):
    pass


_CSS = """
body{font-family:system-ui,sans-serif;margin:2rem;color:#222}
h1{border-bottom:2px solid #2563eb;padding-bottom:.3rem}
table{border-collapse:collapse;margin:1rem 0}
td,th{border:1px solid #ccc;padding:.3rem .6rem;text-align:left}
th{background:#eff6ff}
.badge{display:inline-block;padding:.15rem .5rem;border-radius:.4rem;color:#fff}
.c1{background:#16a34a}.c2{background:#0ea5e9}.c3{background:#d97706}.c4{background:#dc2626}
.warn{background:#fef3c7;border:1px solid #f59e0b;padding:.6rem;border-radius:.4rem}
code{background:#f3f4f6;padding:.1rem .3rem;border-radius:.3rem}
"""


def _badge(confiance) -> str:
    return f'<span class="badge c{confiance}">confiance {confiance}</span>'


def _table(d: Dict[str, Any]) -> str:
    if not isinstance(d, dict) or not d:
        return "<em>—</em>"
    rows = "".join(
        f"<tr><td><code>{html.escape(str(k))}</code></td><td>{html.escape(str(v))}</td></tr>"
        for k, v in d.items())
    return f"<table><tr><th>Clé</th><th>Valeur</th></tr>{rows}</table>"


def rapport_html(fiche_json: str) -> Dict[str, Any]:
    """Génère un rapport HTML autonome depuis une fiche_calcul JSON."""
    try:
        f = json.loads(fiche_json)
    except json.JSONDecodeError as e:
        raise ReportError("fiche_json invalide") from e
    if "resultat" not in f:
        raise ReportError("pas une fiche_calcul (champ 'resultat' absent)")
    c = f.get("confiance", "?")
    warnings = f.get("warnings") or ([f["avertissement"]] if f.get("avertissement") else [])
    doc = f"""<!DOCTYPE html><html lang="fr"><head><meta charset="utf-8">
<title>Note de calcul — {html.escape(str(f.get('modele','')))}</title>
<style>{_CSS}</style></head><body>
<h1>Note de calcul — {html.escape(str(f.get('modele','skill')))}</h1>
<p>{_badge(c)} &nbsp; <code>{html.escape(str(f.get('id_fiche','')))}</code><br>
Horodatage : {html.escape(str(f.get('horodatage','')))} · version code : <code>{html.escape(str(f.get('version_code','')))}</code></p>
<h2>Entrées</h2>{_table(f.get("entrees", {}))}
<h2>Résultat</h2>{_table(f.get("resultat", {}))}
<h2>Hypothèses</h2>{_table(f.get("hypotheses", {}))}
<h2>Marges</h2>{_table(f.get("marges", {}))}
<h2>Vérifications</h2>{_table(f.get("verifications", {}))}
<h2>Versions des dépendances</h2>{_table(f.get("version_dependances", {}))}
{"<h2>Avertissements</h2><div class='warn'><ul>" + "".join(f"<li>{html.escape(str(w))}</li>" for w in warnings) + "</ul></div>" if warnings else ""}
<p><em>Généré localement par Hermes — aucune donnée transmise.</em></p>
</body></html>"""
    return {"format": "html", "html": doc, "taille_octets": len(doc.encode("utf-8"))}


def rapport_pdf(fiche_json: str) -> Dict[str, Any]:
    """PDF via weasyprint si installé (sinon erreur explicite)."""
    try:
        from weasyprint import HTML  # type: ignore
    except ImportError as e:
        raise ReportError("weasyprint non installé : pip install weasyprint (Jinja2+WeasyPrint = rendu PDF avancé)") from e
    r = rapport_html(fiche_json)
    import io
    buf = io.BytesIO()
    HTML(string=r["html"]).write_pdf(buf)
    return {"format": "pdf", "taille_octets": len(buf.getvalue()),
            "note": "PDF généré localement via weasyprint"}
