---
article: docs/hardware/server/hp/run_ilo.md
checked: '2026-11-29'
commit: a3d6a643628f9695a83d74839cf35b03f21dfc40
sources:
- repo: python-ilorest-library
  path: README.rst
  lines: 12-18
  ref: origin/master
  commit: 500968551d563984082414c315943ab5b75e55a8
- repo: python-redfish-utility
  path: README.rst
  lines: 12-16
  ref: origin/master
  commit: 536527b126953b259095688ff411c672ec0384a3
unpinned: 4
---

# docs/hardware/server/hp/run_ilo.md

Article sans date en front matter, très court (6 claims). Les claims Java (JEP 320, `javaws -viewer`) et le HTML5 iLO ne viennent pas d'un dépôt local et n'ont pas pu être lus dans un source : marqués "source missing".

| Severity | Line | Article | Actual |
|---|---|---|---|
| IMPRECISE | docs/hardware/server/hp/run_ilo.md:11 | `[iLOrest](https://github.com/HewlettPackard/python-ilorest-library)` | Le lien pointe vers la bibliothèque Python, pas vers l'outil iLOrest (CLI) qui est dans `HewlettPackard/python-redfish-utility`. Bibliothèque : "The python-ilorest-library is a python library built for interacting with the Redfish API remotely to any BMC" (`README.rst @ origin/master`, 500968551d56). CLI : "The Redfish Utility is a command line interface that allows you to manage servers that take advantage of Redfish APIs" (`python-redfish-utility/README.rst @ origin/master`, 536527b12695). |
| IMPRECISE | docs/hardware/server/hp/run_ilo.md:11 | "Préférer l'accès HTML5 intégré aux iLO récents ou iLOrest" | iLOrest est un outil d'automatisation Redfish (CLI), pas une console distante : il ne remplace pas la console graphique que `javaws` ouvrait. L'alternative console est uniquement le HTML5. Source missing pour la version d'iLO qui introduit le HTML5 IRC (non vérifiable sans doc HPE locale). |
| IMPRECISE | docs/hardware/server/hp/run_ilo.md:24 | `## iDRAC` (dans `hardware/server/hp/`, description "iLO ou iDRAC") | iDRAC est le BMC de Dell, pas de HP. Le dossier `hp/` est trompeur ; le fichier JNLP iDRAC (Dell) est lancé de la même façon mais l'article ne le dit pas. Non sourcé dans un dépôt. |
| IMPRECISE | docs/hardware/server/hp/run_ilo.md:30 | `javaws -viewer` "modifier la configuration de Java" | Source missing : `-viewer` ouvre le Java Control Panel d'Oracle Java 8 (onglet Security, Exception Site List). Cohérent avec le bandeau obsolète, mais aucune source locale pour confirmer, et la commande n'existe plus dès JDK 11. |
| IMPRECISE | docs/hardware/server/hp/run_ilo.md:11 | "supprimé dans Oracle JDK 11+ et OpenJDK" | Plausible (Java Web Start retiré en JDK 11, JEP 320), mais "OpenJDK" est approximatif : OpenJDK n'a jamais embarqué `javaws` (seul IcedTea-Web le fournissait). Source missing (pas de clone openjdk local consulté). |

## Tests

- Clone `--filter=blob:none` de `python-ilorest-library` et `python-redfish-utility` dans `~/Documents/work/src`, lecture du `README.rst` de `HEAD` (master) : confirme que le lien iLOrest pointe vers la bibliothèque et non la CLI.
- Snippets `javaws`: non exécutés (Java Web Start n'existe plus dans aucun JDK actuel, pas de jnlp iLO/iDRAC disponible).
- Freshness : aucun release/CHANGELOG iLO lu (pas de source locale), HTML5 et suppression du Java IRC non vérifiés.

Tally: claims=6 ERROR=0 OUTDATED=0 IMPRECISE=5
