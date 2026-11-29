---
article: docs/networking/cisco/security.md
checked: '2026-11-29'
commit: 221e378b7db5a6252e019f0b06ce3b5540db93a1
sources: []
unpinned: 24
---

# docs/networking/cisco/security.md

Cisco IOS est propriétaire : aucun code source amont à lire dans `~/Documents/work/src`, aucune documentation Cisco consultée dans cette session (pas de WebFetch d'un site tiers, pas de switch ou d'image IOS disponible pour exécuter les commandes). Les 24 claims ci-dessous sont jugées sur la connaissance du comportement IOS/IOS-XE (défauts documentés dans les guides de configuration Catalyst) et restent donc non épinglées (`unpinned: 24`). Aucune contradiction trouvée, 2 points non sourçables.

| Severity | Line | Article | Actual |
|---|---|---|---|
| IMPRECISE | docs/networking/cisco/security.md:99 | "sans cette commande, `maximum`, `violation`, `sticky` et les adresses MAC statiques sont acceptés mais n'ont aucun effet" | Source missing : non vérifié sur un switch réel. Le comportement (commandes acceptées sans `switchport port-security`) varie selon plateforme/version, certaines images rejettent la sous-commande ("not a secure port"). À dater ou nuancer avec la plateforme testée. |
| IMPRECISE | docs/networking/cisco/security.md:149 | "En mode statique, seule l'adresse MAC enregistrée peut se connecter au port" | Vrai avec `maximum 1` (défaut). Avec `maximum 2` (ligne 112), l'adresse statique occupe 1 slot et une 2e MAC est apprise dynamiquement : "seule" n'est plus vrai. Source missing (pas de doc Cisco lue). |

## Tests

- Source amont : aucune (IOS propriétaire), pas de clone concerné.
- Snippets Cisco : non exécutables en conteneur (pas d'émulateur IOS disponible), relus uniquement : syntaxe `access-list 25 permit host`, `access-class 25 in`, `transport input ssh`, `login block-for 120 attempts 3 within 60`, `login quiet-mode access-class 25`, `security passwords min-length 12`, `exec-timeout 5 0`, `ip dhcp snooping [vlan]`, `ip dhcp snooping trust`, `ip dhcp snooping limit rate 100`, `switchport port-security [maximum|violation|mac-address [sticky]]`, `no ip http server`, `no ip http secure-server` : toutes conformes à la syntaxe IOS connue.
- Claims relues et jugées cohérentes avec IOS : lignes VTY 0 4 ou 0 15 ; `access-class` filtre telnet et SSH ; défaut `exec-timeout` 10 minutes et `0 0` = jamais ; `login block-for` bloque pour tous sauf ACL de `quiet-mode` ; `min-length` non rétroactif ; DHCP snooping inactif sans `vlan` et ports untrust par défaut ; port-security désactivé par défaut, max 1, violation `shutdown` par défaut (err-disabled, `shutdown`/`no shutdown`) ; `restrict` jette et journalise, port up ; sticky écrit en running-config seulement.
- Fraîcheur : pas de changement de comportement connu depuis la date de l'article (page de sécurité de base, pas de mention "bientôt"/"par défaut" datable hors défauts IOS ci-dessus).

Tally: claims=24 ERROR=0 OUTDATED=0 IMPRECISE=2
