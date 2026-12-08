import json
import shutil
from datetime import date
from pathlib import Path

from it_risk_monitor import moteur, reporting
from it_risk_monitor.__main__ import main

DATA = Path(__file__).resolve().parent.parent / "data"
JOUR = date(2026, 12, 8)


def test_statut_selon_le_sens_du_seuil():
    d = moteur.charger(DATA)
    dispo, vuln = d.indicateurs["KRI-05"], d.indicateurs["KRI-01"]
    assert moteur.statut(dispo, 99.7) == "Vert"
    assert moteur.statut(dispo, 99.4) == "Orange"
    assert moteur.statut(dispo, 98.9) == "Rouge"
    assert moteur.statut(vuln, 12) == "Rouge" and moteur.statut(vuln, 5) == "Vert"
    assert moteur.statut(vuln, None) == "Donnée manquante"


def test_tableau_kri_tendance_et_duree_hors_appetence():
    kri = {l["id"]: l for l in moteur.tableau_kri(moteur.charger(DATA), "2026-11")}
    assert kri["KRI-01"]["statut"] == "Rouge" and kri["KRI-01"]["tendance"] == "Dégradation"
    assert kri["KRI-01"]["mois_hors_appetence"] == 2
    assert kri["KRI-07"]["mois_hors_appetence"] == 3 and kri["KRI-07"]["tendance"] == "Amélioration"
    assert kri["KRI-08"]["statut"] == "Donnée manquante"


def test_periode_precedente_passage_d_annee():
    assert moteur.periode_precedente("2027-01") == "2026-12"


def test_plan_de_controle_et_constats():
    d = moteur.charger(DATA)
    s = moteur.synthese_controles(d)
    assert s["taux_realisation"] == 70 and len(s["insuffisants"]) == 3
    ouverts = moteur.constats_ouverts(d, JOUR)
    assert [f["id"] for f in ouverts if f["en_retard"]] == ["F05", "F01"]
    assert all(f["statut"] == "ouvert" for f in ouverts)


def test_messages_cles_croisent_kri_et_controles():
    msgs = " ".join(moteur.messages_cles(moteur.charger(DATA), "2026-11", JOUR))
    assert "KRI-01" in msgs and "C03 jugé insuffisant" in msgs
    assert "C06 pas encore réalisé" in msgs
    assert "KRI-08 : aucune mesure pour 2026-11" in msgs


def test_controle_qualite_des_donnees(tmp_path):
    shutil.copytree(DATA, tmp_path / "d")
    ref = json.loads((tmp_path / "d" / "appetence.json").read_text(encoding="utf-8"))
    ref["indicateurs"][0]["alerte"] = 20          # alerte au-dessus de la limite : incohérent
    (tmp_path / "d" / "appetence.json").write_text(json.dumps(ref), encoding="utf-8")
    with open(tmp_path / "d" / "kri_mesures.csv", "a", encoding="utf-8") as f:
        f.write("KRI-02;2026-11;140;Revue IAM\nKRI-99;2026-11;1;x\nKRI-03;2026-11;abc;x\n")
    with open(tmp_path / "d" / "plan_controle_2lod.csv", "a", encoding="utf-8") as f:
        f.write("C11;Contrôle test;Accès;Mensuelle;realise;\n")
    texte = " | ".join(moteur.charger(tmp_path / "d").anomalies)
    for attendu in ["KRI-01 : seuils incohérents", "valeur 140.0 hors plage", "mesure en double",
                    "'KRI-99' inconnu", "non numérique", "C11 réalisé sans résultat"]:
        assert attendu in texte


def test_livrables_fr_en_html_excel(tmp_path):
    assert main(["--periode", "2026-11", "--date", "2026-12-08", "-o", str(tmp_path)]) == 0
    assert "Messages clés" in (tmp_path / "reporting_2026-11_fr.md").read_text(encoding="utf-8")
    assert "Red" in (tmp_path / "reporting_2026-11_en.md").read_text(encoding="utf-8")
    assert (tmp_path / "tableau_de_bord_2026-11.html").exists()
    from openpyxl import load_workbook
    wb = load_workbook(tmp_path / "reporting_2026-11.xlsx")
    assert wb.sheetnames == ["KRI", "Contrôles 2LoD", "Constats ouverts"] and wb["KRI"].max_row == 9
