---
article: docs/hypervisor/esxi/commands/network.md
checked: '2026-11-29'
commit: 9c023ea501f3f76266e963e196e082f76e7412f8
sources: []
unpinned: 5
---

# docs/hypervisor/esxi/commands/network.md

Article cree le 2023-07-16, derniere modification de contenu le 2026-04-20. ESXi (`esxcli`, `vmkping`) est closed source: aucun clone amont n'existe dans `~/Documents/work/src` (verifie par `ls | rg -i 'esx|vmware|govmomi'`, aucun resultat). Les 5 commandes ne sont donc pas validees contre un code source, ni executees (pas de conteneur ESXi possible).

| Severity | Line | Article | Actual |
|---|---|---|---|
| IMPRECISE | docs/hypervisor/esxi/commands/network.md:2 | "lister et gérer l'état des interfaces réseau virtuelles" | Les commandes `nic down/up/list` portent sur les vmnic physiques, pas sur des interfaces virtuelles. Seule `ip interface ipv4 get` concerne les vmk (virtuelles). Reformulation suggeree: interfaces physiques et VMkernel. |
| IMPRECISE | docs/hypervisor/esxi/commands/network.md:15 | `esxcli network nic down -n vmnicX` / `up` | Source missing: namespace `esxcli network nic` non verifiable sans source ESXi. Le lecteur peut couper l'uplink de management sans avertissement (perte d'acces a l'hote). |
| IMPRECISE | docs/hypervisor/esxi/commands/network.md:22 | `esxcli network nic list` "NICs physiques et leur état" | Source missing, non verifie. |
| IMPRECISE | docs/hypervisor/esxi/commands/network.md:28 | `esxcli network vswitch standard list` "vSwitches et leurs uplinks" | Source missing. Ne liste que les vSwitches standard, pas les dvSwitch (`esxcli network vswitch dvs vmware list`). |
| IMPRECISE | docs/hypervisor/esxi/commands/network.md:34 | `esxcli network ip interface ipv4 get` | Source missing, non verifie. |
| IMPRECISE | docs/hypervisor/esxi/commands/network.md:40 | `vmkping <ip>` "Vérifier la connectivité depuis l'hôte" | Source missing. Sans `-I vmkX` le trafic part de l'interface choisie par la table de routage, ce qui peut ne pas tester le vmk voulu. |

## Tests

- `git log` pour dater l'article: ajoute 2023-07-16.
- Recherche d'un clone amont ESXi/VMware: aucun, produit proprietaire.
- Aucun snippet execute: pas d'hote ESXi disponible.

Tally: claims=6 ERROR=0 OUTDATED=0 IMPRECISE=6
