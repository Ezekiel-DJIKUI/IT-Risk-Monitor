# IT risk reporting – 2026-11

_Banque fictive « Banque Exemple » – fonction IT_

## Key risk indicators and risk appetite

| Indicator | Value | Prev. month | Warning / limit | Status | Trend | Months outside appetite |
|---|---|---|---|---|---|---|
| KRI-08 Servers on an unsupported operating system | — | 4 % | 3 / 8 % | Missing data | n/a | 0 |
| KRI-07 Critical vendors without an up-to-date security assessment | 21 % | 22 % | 10 / 20 % | Red | Improving | 3 |
| KRI-01 Critical vulnerabilities unpatched after 30 days | 12 | 7 | 5 / 10 | Red | Worsening | 2 |
| KRI-02 Privileged accounts not reviewed this quarter | 6 % | 4 % | 5 / 10 % | Amber | Worsening | 1 |
| KRI-03 Active accounts of leavers | 1 | 2 | 1 / 5 | Green | Improving | 0 |
| KRI-04 Major IT incidents in the month | 1 | 3 | 2 / 4 | Green | Improving | 0 |
| KRI-05 Critical application availability | 99.7 % | 99.4 % | 99.5 / 99 % | Green | Improving | 0 |
| KRI-06 Failed critical backups not re-run | 0 | 0 | 1 / 3 | Green | Stable | 0 |

## 2LoD control plan

- Completion rate : **70 %**
- Failed controls : **3** (43 %) – C01 Revue des droits d'accès aux applications critiques, C03 Respect des délais de correction des vulnérabilités, C10 Journalisation des accès administrateurs

| Domain | Total | Performed | Failed controls |
|---|---|---|---|
| Accès | 3 | 3 | 2 |
| Vulnérabilités | 1 | 1 | 1 |
| Continuité | 2 | 1 | 0 |
| Tiers | 1 | 0 | 0 |
| Changements | 1 | 1 | 0 |
| Incidents | 1 | 1 | 0 |
| Obsolescence | 1 | 0 | 0 |

## Open findings

| ID | Severity | Owner | Due date | |
|---|---|---|---|---|
| F05 Comptes génériques administrateurs sans traçabilité | Élevée | Production | 2026-11-15 | 23 days overdue |
| F01 Droits excessifs sur l'application de paiements | Élevée | Équipe IAM | 2026-11-30 | 8 days overdue |
| F02 12 vulnérabilités critiques hors délai sur la DMZ | Élevée | Production | 2026-12-15 |  |
| F03 Journaux administrateurs non conservés 12 mois | Moyenne | SOC | 2027-01-31 |  |

## Data quality

- KRI-08 : aucune mesure pour 2026-11
