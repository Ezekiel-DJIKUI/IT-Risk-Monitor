# Reporting risques IT – 2026-11

_Banque fictive « Banque Exemple » – fonction IT_

## Messages clés

- KRI-07 (Prestataires critiques sans évaluation de sécurité à jour) dépasse la limite d'appétence : 21 pour une limite de 20, hors appétence depuis 3 mois ; contrôle 2LoD C06 pas encore réalisé.
- KRI-01 (Vulnérabilités critiques non corrigées au-delà de 30 jours) dépasse la limite d'appétence : 12 pour une limite de 10, hors appétence depuis 2 mois ; confirmé par le contrôle 2LoD C03 jugé insuffisant.
- Données manquantes à obtenir avant diffusion : KRI-08 : aucune mesure pour 2026-11.
- 2 constat(s) de gravité élevée en retard de remédiation : F05 (23 j), F01 (8 j).
- Plan de contrôle réalisé à 70 % ; non réalisés : C05, C06, C09.

## Indicateurs de risque et appétence

| Indicateur | Valeur | Mois préc. | Alerte / limite | Statut | Tendance | Mois hors appétence |
|---|---|---|---|---|---|---|
| KRI-08 Serveurs sur un système hors support | — | 4 % | 3 / 8 % | Donnée manquante | n.d. | 0 |
| KRI-07 Prestataires critiques sans évaluation de sécurité à jour | 21 % | 22 % | 10 / 20 % | Rouge | Amélioration | 3 |
| KRI-01 Vulnérabilités critiques non corrigées au-delà de 30 jours | 12 | 7 | 5 / 10 | Rouge | Dégradation | 2 |
| KRI-02 Comptes à privilèges non revus dans le trimestre | 6 % | 4 % | 5 / 10 % | Orange | Dégradation | 1 |
| KRI-03 Comptes actifs de collaborateurs partis | 1 | 2 | 1 / 5 | Vert | Amélioration | 0 |
| KRI-04 Incidents IT majeurs dans le mois | 1 | 3 | 2 / 4 | Vert | Amélioration | 0 |
| KRI-05 Disponibilité des applications critiques | 99.7 % | 99.4 % | 99.5 / 99 % | Vert | Amélioration | 0 |
| KRI-06 Sauvegardes critiques en échec non rejouées | 0 | 0 | 1 / 3 | Vert | Stable | 0 |

## Plan de contrôle 2LoD

- Taux de réalisation : **70 %**
- Contrôles insuffisants : **3** (43 %) – C01 Revue des droits d'accès aux applications critiques, C03 Respect des délais de correction des vulnérabilités, C10 Journalisation des accès administrateurs

| Domaine | Total | Réalisés | Contrôles insuffisants |
|---|---|---|---|
| Accès | 3 | 3 | 2 |
| Vulnérabilités | 1 | 1 | 1 |
| Continuité | 2 | 1 | 0 |
| Tiers | 1 | 0 | 0 |
| Changements | 1 | 1 | 0 |
| Incidents | 1 | 1 | 0 |
| Obsolescence | 1 | 0 | 0 |

## Constats ouverts

| ID | Gravité | Propriétaire | Échéance | |
|---|---|---|---|---|
| F05 Comptes génériques administrateurs sans traçabilité | Élevée | Production | 2026-11-15 | en retard de 23 j |
| F01 Droits excessifs sur l'application de paiements | Élevée | Équipe IAM | 2026-11-30 | en retard de 8 j |
| F02 12 vulnérabilités critiques hors délai sur la DMZ | Élevée | Production | 2026-12-15 |  |
| F03 Journaux administrateurs non conservés 12 mois | Moyenne | SOC | 2027-01-31 |  |

## Qualité des données

- KRI-08 : aucune mesure pour 2026-11
