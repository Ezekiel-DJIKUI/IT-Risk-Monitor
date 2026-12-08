"""Chargement, contrôle qualité des données et calculs : appétence au risque (KRI), plan de contrôle 2LoD, constats."""
from __future__ import annotations

import csv
import json
from collections import defaultdict
from dataclasses import dataclass, field
from datetime import date
from pathlib import Path

ORDRE = {"Vert": 0, "Orange": 1, "Rouge": 2, "Donnée manquante": 3}


@dataclass
class Indicateur:
    id: str
    categorie: str
    fr: str
    en: str
    unite: str
    sens: str        # "max" : la valeur ne doit pas dépasser les seuils ; "min" : elle ne doit pas descendre en dessous
    alerte: float
    limite: float


@dataclass
class Donnees:
    organisation: str
    indicateurs: dict[str, Indicateur]
    mesures: dict[str, dict[str, float]]          # kri -> période -> valeur
    controles: list[dict[str, str]]
    constats: list[dict[str, str]]
    anomalies: list[str] = field(default_factory=list)


def _csv(chemin: Path) -> list[dict[str, str]]:
    with open(chemin, encoding="utf-8", newline="") as f:
        return [{k: (v or "").strip() for k, v in l.items()} for l in csv.DictReader(f, delimiter=";")]


def charger(dossier: Path) -> Donnees:
    dossier = Path(dossier)
    ref = json.loads((dossier / "appetence.json").read_text(encoding="utf-8"))
    indicateurs = {i["id"]: Indicateur(**i) for i in ref["indicateurs"]}
    anomalies: list[str] = []
    for i in indicateurs.values():
        ordre_ok = i.alerte < i.limite if i.sens == "max" else i.alerte > i.limite
        if not ordre_ok:
            anomalies.append(f"{i.id} : seuils incohérents (alerte {i.alerte}, limite {i.limite}, sens {i.sens})")

    mesures: dict[str, dict[str, float]] = defaultdict(dict)
    for n, l in enumerate(_csv(dossier / "kri_mesures.csv"), start=2):
        if l["kri"] not in indicateurs:
            anomalies.append(f"Mesure ligne {n} : indicateur {l['kri']!r} inconnu")
            continue
        try:
            v = float(l["valeur"].replace(",", "."))
        except ValueError:
            anomalies.append(f"{l['kri']} {l['periode']} : valeur {l['valeur']!r} non numérique")
            continue
        if v < 0 or (indicateurs[l["kri"]].unite == "%" and v > 100):
            anomalies.append(f"{l['kri']} {l['periode']} : valeur {v} hors plage")
        if l["periode"] in mesures[l["kri"]]:
            anomalies.append(f"{l['kri']} {l['periode']} : mesure en double (dernière valeur retenue)")
        mesures[l["kri"]][l["periode"]] = v

    controles = _csv(dossier / "plan_controle_2lod.csv")
    for c in controles:
        if c["statut"] == "realise" and c["resultat"] not in ("satisfaisant", "insuffisant"):
            anomalies.append(f"Contrôle {c['id']} réalisé sans résultat")
    ids_controles = {c["id"] for c in controles}
    constats = _csv(dossier / "constats.csv")
    for f in constats:
        if f["controle"] not in ids_controles:
            anomalies.append(f"Constat {f['id']} rattaché à un contrôle inconnu ({f['controle']})")
    return Donnees(ref["organisation"], indicateurs, dict(mesures), controles, constats, anomalies)


def periode_precedente(periode: str) -> str:
    a, m = map(int, periode.split("-"))
    return f"{a - 1}-12" if m == 1 else f"{a}-{m - 1:02d}"


def statut(ind: Indicateur, valeur: float | None) -> str:
    if valeur is None:
        return "Donnée manquante"
    depasse = (lambda s: valeur > s) if ind.sens == "max" else (lambda s: valeur < s)
    if depasse(ind.limite):
        return "Rouge"
    if depasse(ind.alerte):
        return "Orange"
    return "Vert"


def tendance(ind: Indicateur, actuel: float | None, precedent: float | None) -> str:
    if actuel is None or precedent is None or actuel == precedent:
        return "Stable" if actuel is not None and actuel == precedent else "n.d."
    mieux = actuel < precedent if ind.sens == "max" else actuel > precedent
    return "Amélioration" if mieux else "Dégradation"


def tableau_kri(d: Donnees, periode: str) -> list[dict]:
    lignes = []
    prec = periode_precedente(periode)
    for ind in d.indicateurs.values():
        serie = d.mesures.get(ind.id, {})
        v, vp = serie.get(periode), serie.get(prec)
        st = statut(ind, v)
        # nombre de mois consécutifs hors appétence (orange ou rouge), en remontant depuis la période
        consecutifs, p = 0, periode
        while statut(ind, serie.get(p)) in ("Orange", "Rouge"):
            consecutifs, p = consecutifs + 1, periode_precedente(p)
        lignes.append({"id": ind.id, "categorie": ind.categorie, "fr": ind.fr, "en": ind.en, "unite": ind.unite,
                       "valeur": v, "precedent": vp, "alerte": ind.alerte, "limite": ind.limite, "statut": st,
                       "statut_precedent": statut(ind, vp), "tendance": tendance(ind, v, vp),
                       "mois_hors_appetence": consecutifs})
    return sorted(lignes, key=lambda l: (-ORDRE[l["statut"]], -l["mois_hors_appetence"], l["id"]))


def qualite_periode(d: Donnees, periode: str) -> list[str]:
    return [f"{i} : aucune mesure pour {periode}" for i in d.indicateurs if periode not in d.mesures.get(i, {})]


def synthese_controles(d: Donnees) -> dict:
    total = len(d.controles)
    realises = [c for c in d.controles if c["statut"] == "realise"]
    insuffisants = [c for c in realises if c["resultat"] == "insuffisant"]
    par_domaine: dict[str, dict[str, int]] = defaultdict(lambda: {"total": 0, "realises": 0, "insuffisants": 0})
    for c in d.controles:
        dom = par_domaine[c["domaine"]]
        dom["total"] += 1
        dom["realises"] += c["statut"] == "realise"
        dom["insuffisants"] += c["resultat"] == "insuffisant"
    return {
        "total": total,
        "taux_realisation": round(100 * len(realises) / total) if total else 0,
        "taux_insuffisant": round(100 * len(insuffisants) / len(realises)) if realises else 0,
        "non_realises": [c for c in d.controles if c["statut"] != "realise"],
        "insuffisants": insuffisants,
        "par_domaine": dict(par_domaine),
    }


def constats_ouverts(d: Donnees, aujourd_hui: date) -> list[dict]:
    res = []
    for f in d.constats:
        if f["statut"] != "ouvert":
            continue
        ech = date.fromisoformat(f["echeance"])
        res.append({**f, "en_retard": ech < aujourd_hui, "retard_jours": max(0, (aujourd_hui - ech).days)})
    rang = {"Élevée": 0, "Moyenne": 1, "Faible": 2}
    return sorted(res, key=lambda f: (not f["en_retard"], rang.get(f["gravite"], 3), f["echeance"]))


def messages_cles(d: Donnees, periode: str, aujourd_hui: date) -> list[str]:
    """Points d'attention à remonter, croisant indicateurs, contrôles et constats d'un même domaine."""
    kri = tableau_kri(d, periode)
    ctrl = synthese_controles(d)
    ouverts = constats_ouverts(d, aujourd_hui)
    msgs = []
    for l in kri:
        if l["statut"] == "Rouge":
            m = f"{l['id']} ({l['fr']}) dépasse la limite d'appétence : {l['valeur']:g} pour une limite de {l['limite']:g}"
            if l["mois_hors_appetence"] > 1:
                m += f", hors appétence depuis {l['mois_hors_appetence']} mois"
            liés = [c["id"] for c in ctrl["insuffisants"] if c["domaine"] == l["categorie"]]
            if liés:
                m += f" ; confirmé par le contrôle 2LoD {', '.join(liés)} jugé insuffisant"
            absents = [c["id"] for c in ctrl["non_realises"] if c["domaine"] == l["categorie"]]
            if absents:
                m += f" ; contrôle 2LoD {', '.join(absents)} pas encore réalisé"
            msgs.append(m + ".")
    manquants = qualite_periode(d, periode)
    if manquants:
        msgs.append("Données manquantes à obtenir avant diffusion : " + "; ".join(manquants) + ".")
    retard = [f for f in ouverts if f["en_retard"] and f["gravite"] == "Élevée"]
    if retard:
        msgs.append(f"{len(retard)} constat(s) de gravité élevée en retard de remédiation : "
                    + ", ".join(f"{f['id']} ({f['retard_jours']} j)" for f in retard) + ".")
    if ctrl["non_realises"]:
        msgs.append(f"Plan de contrôle réalisé à {ctrl['taux_realisation']} % ; non réalisés : "
                    + ", ".join(c["id"] for c in ctrl["non_realises"]) + ".")
    return msgs
