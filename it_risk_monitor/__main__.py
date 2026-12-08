"""python -m it_risk_monitor --periode 2026-11 --date 2026-12-08 -o sortie"""
from __future__ import annotations

import argparse
from datetime import date
from pathlib import Path

from . import moteur, reporting

DATA = Path(__file__).resolve().parent.parent / "data"


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(prog="it_risk_monitor", description="Reporting mensuel des risques IT : KRI, appétence, contrôles 2LoD.")
    p.add_argument("--donnees", type=Path, default=DATA)
    p.add_argument("--periode", required=True, help="mois du reporting (AAAA-MM)")
    p.add_argument("--date", type=date.fromisoformat, default=date.today())
    p.add_argument("-o", "--sortie", type=Path, default=Path("sortie"))
    a = p.parse_args(argv)

    d = moteur.charger(a.donnees)
    a.sortie.mkdir(parents=True, exist_ok=True)
    for langue in ("fr", "en"):
        (a.sortie / f"reporting_{a.periode}_{langue}.md").write_text(
            reporting.markdown(d, a.periode, a.date, langue), encoding="utf-8")
    (a.sortie / f"tableau_de_bord_{a.periode}.html").write_text(reporting.html_dashboard(d, a.periode, a.date), encoding="utf-8")
    xlsx = reporting.excel(d, a.periode, a.date, a.sortie / f"reporting_{a.periode}.xlsx")

    kri = moteur.tableau_kri(d, a.periode)
    print(f"KRI rouges : {sum(l['statut'] == 'Rouge' for l in kri)} | oranges : {sum(l['statut'] == 'Orange' for l in kri)}")
    print(f"Anomalies de données : {len(d.anomalies) + len(moteur.qualite_periode(d, a.periode))}")
    print(f"Livrables dans {a.sortie}/" + ("" if xlsx else " (Excel non produit : installer openpyxl)"))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
