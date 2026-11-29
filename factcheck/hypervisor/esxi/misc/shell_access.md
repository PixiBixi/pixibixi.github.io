---
article: docs/hypervisor/esxi/misc/shell_access.md
checked: '2026-11-29'
commit: e0f830eeb33121248a31e40729dc2ee09e3b6785
sources: []
unpinned: 6
---

# docs/hypervisor/esxi/misc/shell_access.md

Article daté du 2023-07-16 (premier commit). ESXi est closed source : aucun clone local à lire, les affirmations reposent sur la doc VMware/Broadcom, non récupérée dans cette session (redirection Broadcom non suivie). Tout ce qui est marqué "source missing" n'est pas validé.

| Severity | Line | Article | Actual |
|---|---|---|---|
| ERROR | docs/hypervisor/esxi/misc/shell_access.md:25-26 | "Une fois le serveur rebooted, il faut faire les touches `Alt+F2` pour accéder à la console ESXi" | Pas de reboot nécessaire : activer le service ESXi Shell le démarre immédiatement. Et `Alt+F2` ne mène pas au shell : depuis la DCUI c'est `Alt+F1` qui ouvre le shell, `Alt+F2` revient à la DCUI (documentation vSphere, "Access the ESXi Shell from the DCUI", source missing : texte verbatim non relu dans cette session). Un lecteur qui suit l'article reste sur la DCUI. |
| IMPRECISE | docs/hypervisor/esxi/misc/shell_access.md:10 | "celle-ci est désactivée par défaut.." | Vrai pour ESXi Shell et SSH (désactivés par défaut), mais "la console" est ambigu (DCUI, ESXi Shell, SSH) et la phrase finit par `..`. Source missing. |
| IMPRECISE | docs/hypervisor/esxi/misc/shell_access.md:17-19 | "`Enable ESXi Shell` ... Activer SSH" | Le menu "Troubleshooting Mode Options" propose 2 entrées distinctes, `Enable ESXi Shell` et `Enable SSH`; l'article n'en cite qu'une et décrit l'autre comme une sous-puce. Source missing. |
| IMPRECISE | docs/hypervisor/esxi/misc/shell_access.md:6-26 | description "Activer et accéder au shell ESXi en SSH" | Aucune commande `ssh` n'est donnée, et la connexion SSH est sans doute bloquée si le lockdown mode est actif; les timeouts (`ESXiShellTimeOut`, `ESXiShellInteractiveTimeOut`) ne sont pas mentionnés. Source missing. |
| IMPRECISE | docs/hypervisor/esxi/misc/shell_access.md:21 | "Press Enter afin d'activer le service" | Enter fait un toggle (l'entrée bascule en `Disable ...`), pas seulement une activation. Source missing. |
| IMPRECISE | docs/hypervisor/esxi/misc/shell_access.md:14 | "presser F2 ... `System Customization`" | Cohérent avec la DCUI standard, non vérifié contre la version courante (ESXi 8.x). Source missing. |

## Tests

- `git log --diff-filter=A` pour la date : 2023-07-16.
- Recherche d'un clone local ESXi/VMware dans `~/Documents/work/src` : aucun (produit closed source).
- WebFetch de la doc vSphere 8 : redirigé vers Broadcom techdocs, non suivi. Aucun snippet exécutable dans l'article (pas de bloc de code).
- Freshness pass : non concluant faute de source accessible.

Tally: claims=7 ERROR=1 OUTDATED=0 IMPRECISE=5
