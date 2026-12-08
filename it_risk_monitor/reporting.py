"""Reporting mensuel : Markdown (FR/EN), tableau de bord HTML et classeur Excel."""
from __future__ import annotations

import html
from datetime import date
from pathlib import Path

from . import moteur
from .moteur import Donnees

COULEUR = {"Vert": "#15803d", "Orange": "#d97706", "Rouge": "#b42318", "Donnée manquante": "#64748b"}
EN = {"Vert": "Green", "Orange": "Amber", "Rouge": "Red", "Donnée manquante": "Missing data",
      "Amélioration": "Improving", "Dégradation": "Worsening", "Stable": "Stable", "n.d.": "n/a"}
TXT = {
    "fr": {"titre": "Reporting risques IT", "kri": "Indicateurs de risque et appétence", "ind": "Indicateur",
           "val": "Valeur", "prec": "Mois préc.", "seuils": "Alerte / limite", "st": "Statut", "tend": "Tendance",
           "mois": "Mois hors appétence", "ctrl": "Plan de contrôle 2LoD", "real": "Taux de réalisation",
           "insuf": "Contrôles insuffisants", "const": "Constats ouverts", "qual": "Qualité des données",
           "msg": "Messages clés", "dom": "Domaine", "faits": "Réalisés", "ech": "Échéance", "grav": "Gravité", "prop": "Propriétaire"},
    "en": {"titre": "IT risk reporting", "kri": "Key risk indicators and risk appetite", "ind": "Indicator",
           "val": "Value", "prec": "Prev. month", "seuils": "Warning / limit", "st": "Status", "tend": "Trend",
           "mois": "Months outside appetite", "ctrl": "2LoD control plan", "real": "Completion rate",
           "insuf": "Failed controls", "const": "Open findings", "qual": "Data quality",
           "msg": "Key messages", "dom": "Domain", "faits": "Performed", "ech": "Due date", "grav": "Severity", "prop": "Owner"},
}


def _fmt(v) -> str:
    return "—" if v is None else f"{v:g}"


def _tr(mot: str, langue: str) -> str:
    return EN.get(mot, mot) if langue == "en" else mot


def markdown(d: Donnees, periode: str, aujourd_hui: date, langue: str = "fr") -> str:
    t = TXT[langue]
    kri = moteur.tableau_kri(d, periode)
    ctrl = moteur.synthese_controles(d)
    md = [f"# {t['titre']} – {periode}", "", f"_{d.organisation}_", ""]
    if langue == "fr":
        md += [f"## {t['msg']}", ""] + [f"- {m}" for m in moteur.messages_cles(d, periode, aujourd_hui)] + [""]
    md += [f"## {t['kri']}", "",
           f"| {t['ind']} | {t['val']} | {t['prec']} | {t['seuils']} | {t['st']} | {t['tend']} | {t['mois']} |",
           "|---|---|---|---|---|---|---|"]
    for l in kri:
        u = " %" if l["unite"] == "%" else ""
        vu = lambda v: "—" if v is None else f"{v:g}{u}"
        md.append(f"| {l['id']} {l[langue]} | {vu(l['valeur'])} | {vu(l['precedent'])} | "
                  f"{l['alerte']:g} / {l['limite']:g}{u} | {_tr(l['statut'], langue)} | {_tr(l['tendance'], langue)} | "
                  f"{l['mois_hors_appetence']} |")
    md += ["", f"## {t['ctrl']}", "", f"- {t['real']} : **{ctrl['taux_realisation']} %**",
           f"- {t['insuf']} : **{len(ctrl['insuffisants'])}** ({ctrl['taux_insuffisant']} %) – "
           + ", ".join(f"{c['id']} {c['controle']}" for c in ctrl["insuffisants"]), "",
           f"| {t['dom']} | Total | {t['faits']} | {t['insuf']} |", "|---|---|---|---|"]
    for dom, s in ctrl["par_domaine"].items():
        md.append(f"| {dom} | {s['total']} | {s['realises']} | {s['insuffisants']} |")
    md += ["", f"## {t['const']}", "", f"| ID | {t['grav']} | {t['prop']} | {t['ech']} | |", "|---|---|---|---|---|"]
    for f in moteur.constats_ouverts(d, aujourd_hui):
        retard = (f"en retard de {f['retard_jours']} j" if langue == "fr" else f"{f['retard_jours']} days overdue") \
            if f["en_retard"] else ""
        md.append(f"| {f['id']} {f['constat']} | {f['gravite']} | {f['proprietaire']} | {f['echeance']} | {retard} |")
    qualite = d.anomalies + moteur.qualite_periode(d, periode)
    if qualite:
        md += ["", f"## {t['qual']}", ""] + [f"- {a}" for a in qualite]
    return "\n".join(md) + "\n"


def html_dashboard(d: Donnees, periode: str, aujourd_hui: date) -> str:
    e = html.escape
    kri = moteur.tableau_kri(d, periode)
    ctrl = moteur.synthese_controles(d)
    ouverts = moteur.constats_ouverts(d, aujourd_hui)
    tuiles = [("KRI en rouge", sum(l["statut"] == "Rouge" for l in kri)),
              ("KRI en orange", sum(l["statut"] == "Orange" for l in kri)),
              ("Plan de contrôle réalisé", f"{ctrl['taux_realisation']} %"),
              ("Contrôles insuffisants", len(ctrl["insuffisants"])),
              ("Constats en retard", sum(f["en_retard"] for f in ouverts))]
    badge = lambda s: f"<span class='b' style='background:{COULEUR[s]}'>{e(s)}</span>"
    lignes = "".join(
        f"<tr><td>{l['id']}</td><td>{e(l['fr'])}</td><td>{_fmt(l['valeur'])}</td><td>{_fmt(l['precedent'])}</td>"
        f"<td>{l['alerte']:g} / {l['limite']:g}</td><td>{badge(l['statut'])}</td><td>{l['tendance']}</td></tr>" for l in kri)
    msgs = "".join(f"<li>{e(m)}</li>" for m in moteur.messages_cles(d, periode, aujourd_hui))
    tu = "".join(f"<div class='t'><div class='v'>{v}</div>{e(k)}</div>" for k, v in tuiles)
    return f"""<!DOCTYPE html><html lang="fr"><head><meta charset="utf-8"><title>Risques IT – {periode}</title>
<style>body{{font-family:system-ui,sans-serif;margin:2rem;max-width:1100px;color:#1e293b}}h1{{color:#00915a}}
.ts{{display:flex;gap:1rem;flex-wrap:wrap}}.t{{background:#f1f5f9;border-radius:10px;padding:1rem;min-width:160px}}
.v{{font-size:1.8rem;font-weight:700}}table{{border-collapse:collapse;width:100%}}td,th{{border-bottom:1px solid #e2e8f0;padding:.4rem;font-size:.9rem;text-align:left}}
.b{{color:#fff;border-radius:6px;padding:.1rem .5rem}}</style></head><body>
<h1>Reporting risques IT – {periode}</h1><p><i>{e(d.organisation)}</i></p><div class="ts">{tu}</div>
<h2>Messages clés</h2><ul>{msgs}</ul>
<h2>Indicateurs et appétence au risque</h2><table><tr><th>ID</th><th>Indicateur</th><th>Valeur</th><th>Mois préc.</th>
<th>Alerte / limite</th><th>Statut</th><th>Tendance</th></tr>{lignes}</table></body></html>"""


def excel(d: Donnees, periode: str, aujourd_hui: date, chemin: Path) -> bool:
    """Classeur Excel (une feuille par thème). Renvoie False si openpyxl n'est pas installé."""
    try:
        from openpyxl import Workbook
        from openpyxl.styles import Font, PatternFill
    except ImportError:
        return False
    wb = Workbook()
    ws = wb.active
    ws.title = "KRI"
    ws.append(["ID", "Catégorie", "Indicateur", "Valeur", "Mois précédent", "Alerte", "Limite", "Statut", "Tendance",
               "Mois hors appétence"])
    for l in moteur.tableau_kri(d, periode):
        ws.append([l["id"], l["categorie"], l["fr"], l["valeur"], l["precedent"], l["alerte"], l["limite"],
                   l["statut"], l["tendance"], l["mois_hors_appetence"]])
        ws.cell(ws.max_row, 8).fill = PatternFill("solid", fgColor=COULEUR[l["statut"]].lstrip("#"))
        ws.cell(ws.max_row, 8).font = Font(color="FFFFFF", bold=True)
    ws2 = wb.create_sheet("Contrôles 2LoD")
    ws2.append(["ID", "Contrôle", "Domaine", "Fréquence", "Statut", "Résultat"])
    for c in d.controles:
        ws2.append([c["id"], c["controle"], c["domaine"], c["frequence"], c["statut"], c["resultat"]])
    ws3 = wb.create_sheet("Constats ouverts")
    ws3.append(["ID", "Contrôle", "Constat", "Gravité", "Propriétaire", "Échéance", "Jours de retard"])
    for f in moteur.constats_ouverts(d, aujourd_hui):
        ws3.append([f["id"], f["controle"], f["constat"], f["gravite"], f["proprietaire"], f["echeance"], f["retard_jours"]])
    for feuille in wb.worksheets:
        for cell in feuille[1]:
            cell.font = Font(bold=True)
        for col in feuille.columns:
            feuille.column_dimensions[col[0].column_letter].width = min(60, max(10, max(len(str(c.value or "")) for c in col) + 2))
    wb.save(chemin)
    return True
