# IT-Risk-Monitor — reporting des risques IT : indicateurs, appétence au risque et contrôles de 2e ligne

Outil en Python qui automatise et fiabilise le **reporting mensuel des risques IT** d'une fonction de contrôle de deuxième ligne (2LoD) : suivi des indicateurs de risque (KRI) par rapport aux seuils d'**appétence au risque**, suivi du **plan de contrôle 2LoD** et des **constats** ouverts.

> Projet personnel – 2026 (en cours). Toutes les données décrivent une banque **fictive**.

## Pourquoi

Un reporting de risques IT repose souvent sur des fichiers consolidés à la main, chaque mois, depuis plusieurs sources. Les erreurs viennent rarement des calculs mais des données : un indicateur manquant, une valeur saisie en double, des seuils incohérents. L'objectif est un reporting **reproductible, contrôlé et lisible**, qui fait ressortir ce que la direction doit savoir.

## Ce que fait l'outil

1. **Appétence au risque** : chaque KRI a un seuil d'alerte et une limite (dans les deux sens : « ne pas dépasser » ou « ne pas descendre sous »). Statut vert, orange ou rouge, tendance par rapport au mois précédent et **nombre de mois consécutifs hors appétence**.
2. **Plan de contrôle 2LoD** : taux de réalisation, contrôles jugés insuffisants, synthèse par domaine.
3. **Constats** : constats ouverts, triés par retard puis gravité.
4. **Messages clés** : croisement automatique d'un KRI rouge avec les contrôles du même domaine (par exemple : « vulnérabilités hors appétence depuis 2 mois, confirmé par le contrôle C03 jugé insuffisant »).
5. **Qualité des données** : seuils incohérents, indicateur inconnu, valeur non numérique ou hors plage, doublon, contrôle réalisé sans résultat, mesure manquante pour le mois.
6. **Livrables** : reporting Markdown en **français et en anglais**, tableau de bord HTML, classeur **Excel** (une feuille par thème, statuts colorés).

## Utilisation

```bash
pip install openpyxl          # uniquement pour l'export Excel
python -m it_risk_monitor --periode 2026-11 --date 2026-12-08 -o sortie
python -m pytest -q
```

Données d'entrée dans `data/` : `appetence.json` (KRI et seuils), `kri_mesures.csv`, `plan_controle_2lod.csv`, `constats.csv`.

## Résultat sur l'exemple (novembre 2026)

- **2 KRI au rouge** : vulnérabilités critiques non corrigées (12 pour une limite de 10, en dégradation, confirmé par un contrôle insuffisant) et prestataires critiques non évalués (hors appétence depuis 3 mois).
- Plan de contrôle réalisé à **70 %**, **3 contrôles insuffisants**, **2 constats graves en retard**.
- **1 donnée manquante** signalée avant diffusion (KRI-08).

## Limites et pistes

- Les seuils et indicateurs sont des exemples ; dans une banque, ils découlent de l'appétence au risque validée par la direction.
- Pistes : historique sur 12 mois avec graphiques, rattachement des KRI à une taxonomie de risques opérationnels, export PowerPoint du reporting.
