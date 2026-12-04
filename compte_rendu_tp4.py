import sys

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.platypus import (
    HRFlowable,
    Paragraph,
    SimpleDocTemplate,
    Spacer,
    Table,
    TableStyle,
)

AUTHOR = "Fedi Berrima"
REPO = "https://github.com/BerrimaFedi/dataops"
CI_RUN = "https://github.com/BerrimaFedi/dataops/actions/runs/45874895282"
NIGHTLY_RUN = "https://github.com/BerrimaFedi/dataops/actions/runs/47302750638"
PR_SUPPLIER = "https://github.com/BerrimaFedi/dataops/pull/1"
PR_COLLEAGUE = "https://github.com/BerrimaFedi/dataops/pull/2"

BLUE = colors.HexColor("#1D4ED8")
DARK = colors.HexColor("#0F172A")
TEXT = colors.HexColor("#1E293B")
MUTED = colors.HexColor("#475569")
BORDER = colors.HexColor("#E2E8F0")
LIGHT = colors.HexColor("#F8FAFC")
GREEN = "#059669"
RED = "#DC2626"


def link(url):
    return f"<link href='{url}' color='#2563EB'><u>{url.replace('https://', '')}</u></link>"


def build(filename="Compte_Rendu_TP4_Fedi_Berrima.pdf"):
    doc = SimpleDocTemplate(filename, pagesize=A4, leftMargin=42, rightMargin=42, topMargin=36, bottomMargin=32)
    base = getSampleStyleSheet()["Normal"]
    title = ParagraphStyle("t", parent=base, fontName="Helvetica-Bold", fontSize=17, leading=21, textColor=DARK)
    sub = ParagraphStyle("s", parent=base, fontSize=9.5, leading=13, textColor=MUTED)
    h2 = ParagraphStyle("h", parent=base, fontName="Helvetica-Bold", fontSize=11, leading=14, textColor=BLUE,
                        spaceBefore=8, spaceAfter=4)
    body = ParagraphStyle("b", parent=base, fontSize=9, leading=12.5, textColor=TEXT, spaceAfter=3)
    cell = ParagraphStyle("c", parent=base, fontSize=8.3, leading=10.5, textColor=TEXT)
    head = ParagraphStyle("hd", parent=cell, fontName="Helvetica-Bold", textColor=colors.white)

    def table(rows, widths, header_color=DARK):
        t = Table([[Paragraph(c, head) for c in rows[0]]] + [[Paragraph(c, cell) for c in r] for r in rows[1:]],
                  colWidths=widths)
        t.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0), header_color),
            ("VALIGN", (0, 0), (-1, -1), "TOP"),
            ("BOX", (0, 0), (-1, -1), 0.8, BORDER),
            ("INNERGRID", (0, 0), (-1, -1), 0.5, BORDER),
            ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, LIGHT]),
            ("TOPPADDING", (0, 0), (-1, -1), 3),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 3),
        ]))
        return t

    ok = f"<font color='{GREEN}'><b>vert</b></font>"
    ko = f"<font color='{RED}'><b>rouge</b></font>"

    s = []
    s.append(Paragraph("Compte rendu — TP 4 : Une vraie porte de qualité", title))
    s.append(Paragraph("Contrat de données, Pandera et GitHub Actions", sub))
    s.append(Spacer(1, 4))
    meta = Table([[
        Paragraph(f"<b>Étudiant :</b> {AUTHOR}", body),
        Paragraph("<b>Module :</b> DataOps", body),
        Paragraph("<b>Date :</b> 4 décembre 2026", body),
    ], [
        Paragraph(f"<b>Dépôt :</b> {link(REPO)}", body), "", "",
    ]], colWidths=[190, 150, 171])
    meta.setStyle(TableStyle([
        ("SPAN", (0, 1), (-1, 1)),
        ("BACKGROUND", (0, 0), (-1, -1), LIGHT),
        ("BOX", (0, 0), (-1, -1), 0.8, BORDER),
        ("TOPPADDING", (0, 0), (-1, -1), 4),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 2),
    ]))
    s.append(meta)
    s.append(HRFlowable(width="100%", thickness=1.5, color=BLUE, spaceBefore=8, spaceAfter=2))

    s.append(Paragraph("Liens à rendre", h2))
    s.append(table([
        ["Livrable", "Lien", "Résultat"],
        ["Exécution verte du workflow <b>CI</b> sur <code>main</code>", link(CI_RUN),
         f"lint, python-tests, data-quality : {ok}. Résumé : 5 pays, <b>Total 8835.40</b>. Artefact <code>dbt-results</code>."],
        ["Exécution manuelle du workflow <b>Nightly</b> sur <code>main</code>", link(NIGHTLY_RUN),
         f"<code>rebuild-and-docs</code> {ok} (workflow_dispatch). Artefact <code>dbt-docs</code>."],
    ], [118, 205, 188], header_color=BLUE))

    s.append(Paragraph("Étape 0 — Pourquoi la CI du TP1 était rouge", h2))
    s.append(Paragraph(
        "Depuis le TP2, les CSV de <code>data/raw/</code> sont gérés par DVC : Git ne contient que le pointeur "
        "<code>data/raw.dvc</code>. La machine de la CI clone le dépôt sans les données, donc le pipeline échoue sur "
        "<code>FileNotFoundError: data/raw/orders_day1.csv</code>, sans que personne n'ait touché au code. "
        "Correction : un échantillon de test <code>tests/fixtures/orders_sample.csv</code> (35 commandes, résultat connu "
        "8 835,40) versionné dans Git.", body))

    s.append(Paragraph("Ce qui a été ajouté et vérifié en local", h2))
    s.append(table([
        ["Fichier", "Rôle", "Vérification"],
        ["<code>contracts/orders.yaml</code>", "Contrat ODCS v3.2 : colonnes, types, champs obligatoires.",
         "lint valide ; ci et day2 : valid, 13 checks ; day3 : invalid (<code>unit_price</code> manquant), exit 1."],
        ["<code>pipeline/schema.py</code> + <code>load_raw.py</code>", "Pandera valide le fichier entier avant chargement.",
         "J1 : 35 lignes, exit 0 ; J2 : REFUSED (prix implausibles) ; J3 : REFUSED (<code>price</code>/<code>unit_price</code>), exit 1."],
        ["<code>report_md.py</code>", "Rapport Markdown et test de régression.",
         "8835.40 : exit 0 ; 9999 : <code>REGRESSION</code>, exit 1."],
        ["<code>.github/workflows/ci.yml</code>", "3 jobs enchaînés : lint → python-tests → data-quality.",
         "Sur PR et push vers main ; résumé + artefact."],
        ["<code>.github/workflows/nightly.yml</code>", "Chaque nuit à 5 h UTC + bouton Run workflow.",
         "Reconstruit tout et publie la doc dbt."],
    ], [128, 165, 218]))

    s.append(Paragraph("La porte refuse les mauvais changements", h2))
    s.append(table([
        ["Pull request", "lint", "python-tests", "data-quality", "Décision"],
        [f"<b>#1</b> Fournisseur : <code>unit_price</code> devient <code>price</code><br/>{link(PR_SUPPLIER)}",
         ok, ok, f"{ko} : « Data contract on the sample »", "Fermée sans fusion"],
        [f"<b>#2</b> Collègue : quantités &gt; -5 acceptées<br/>{link(PR_COLLEAGUE)}",
         ok, f"{ko} : <code>test_negative_quantity_is_rejected</code>", "sauté (<code>needs</code>)", "Fermée sans fusion"],
    ], [170, 35, 110, 110, 86]))

    s.append(Paragraph("Conclusion", h2))
    s.append(Paragraph(
        "Chaque changement, de code ou de données, est maintenant vérifié par une machine avant d'arriver dans <code>main</code> : "
        "le contrat juge la forme du fichier, Pandera le fichier entier, dbt chaque ligne, pytest le code et le chiffre de "
        "référence le résultat final. Une pull request rouge ne se fusionne pas. Les avertissements « Node.js 20 is deprecated » "
        "affichés par GitHub sont informatifs et ne font échouer aucun job.", body))

    doc.build(s)
    print(f"PDF generated: {filename}")


if __name__ == "__main__":
    build(sys.argv[1] if len(sys.argv) > 1 else "Compte_Rendu_TP4_Fedi_Berrima.pdf")
