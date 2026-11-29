---
article: docs/cloud/azure/aks_limitations.md
checked: '2026-11-29'
commit: b5454b44517543fef11b9d807fe12391e13266ad
sources: []
unpinned: 3
---

# docs/cloud/azure/aks_limitations.md

Article daté du 2025-08-25 (git). Pas de code source upstream pour ces claims (doc Microsoft uniquement, repo `azure-aks-docs-pr` privé), donc les 3 sources sont non épinglées sur un clone local.

| Severity | Line | Article | Actual |
|---|---|---|---|
| ERROR | docs/cloud/azure/aks_limitations.md:16 | "Ce paramètre indique à Azure le nombre d'IPs à **réserver** par node." | Vrai uniquement pour Azure CNI Node Subnet (legacy), jamais précisé dans l'article. Avec Azure CNI Overlay, les pods n'utilisent pas d'IP du subnet (CIDR pod séparé), et Pod Subnet utilise un subnet pods dédié. `concepts-network-legacy-cni.md @ ccbb339`: "Each node has a configuration parameter for the maximum number of pods that it supports. The equivalent number of IP addresses per node are then reserved up front for that node." Et `concepts-network-ip-address-planning.md @ 1d5dc70`: "With overlay networks, like Azure CNI Overlay, your subnet needs to be large enough to assign IPs to your nodes. Pods are assigned IPs from a separate, private CIDR range and won't require VNet IPs." |
| ERROR | docs/cloud/azure/aks_limitations.md:33 | "nous pourrons ainsi schedule 8 noeuds à la place de 3" | Incohérent avec la ligne 16 qui conclut à 2 nodes (3*100 > 255). Avec 100 pods par node (+1 IP node), 255/101 donne 2 nodes. Il faut dire "à la place de 2". |
| ERROR | docs/cloud/azure/aks_limitations.md:33 | "Ce paramètre a un minimum à 30" | Le minimum est 10, 30 est la valeur par défaut d'Azure CNI legacy. 10 n'est permis que si chaque node pool a au moins 3 nodes (espace minimal de 30 pods). `concepts-network-ip-address-planning.md @ 1d5dc70`: "The minimum value that can be set for maximum pods per node is 10 if and only if the configuration of each node pool has space for a minimum of 30 pods." Tableau: "Azure CNI \| 10 \| 250". Défaut: "Azure CNI (Legacy) \| 30". |
| IMPRECISE | docs/cloud/azure/aks_limitations.md:14 | "un /24 soit 255 IPs disponibles" | Un /24 fait 256 adresses, et Azure en réserve 5 par subnet (251 utilisables, connaissance Azure VNet, source missing sur les pages AKS lues). Le résultat (2 nodes, 8 nodes) ne change pas. La doc AKS donne: "That same basic /24 subnet range can only support a maximum of 8 nodes in the cluster" (30 pods par node). |
| IMPRECISE | docs/cloud/azure/aks_limitations.md:16 | "Nous pouvons donc déployer uniquement 2 nodes dans ce subnet" | Ne compte pas le surge d'upgrade: avec 2 nodes il ne reste pas de bloc libre pour un node supplémentaire. `concepts-network-ip-address-planning.md @ 1d5dc70`: "This rolling upgrade process requires a minimum of one additional block of IP addresses to be available." Même remarque pour les 8 nodes de la ligne 33 (en pratique 7 avec max surge 1). |
| IMPRECISE | docs/cloud/azure/aks_limitations.md:18-33 | "vous pouvez compter vos pods par node" + commande `kubectl get pods -A ...` | La commande compte tous les pods assignés (y compris hostNetwork, DaemonSets, pods Succeeded/Failed) sur un instant T, pas le pic. Le max pods est un plafond par node: 25 observés ne dit rien du pic, d'où une marge à prévoir. De plus l'article ne mentionne pas Azure CNI Overlay (250 pods par node par défaut, sans IPs VNet) ni Pod Subnet, alors que `concepts-network-cni-overview.md @ 8036a30` classe Node Subnet en "legacy" ("Inefficient use of IPs for virtual networks") et annonce la retraite de kubenet au 31 mars 2028. |

## Tests

- Clone de `MicrosoftDocs/azure-aks-docs` : échec (`could not read Username`, repo privé; seul `azure-aks-docs-pr` existe, privé aussi). Sources lues via `learn.microsoft.com` (WebFetch, pages datées 2026-04 à 2026-07).
- Commande `kubectl get pods -A -o jsonpath=...`: non exécutée, aucun cluster disponible. Relue: syntaxe jsonpath valide, la sortie `uniq -c` réelle a des espaces en tête, l'exemple n'en montre pas (cosmétique).
- Calculs refaits à la main: 255/101 = 2,5 donc 2 nodes (100 pods + 1 IP node), 255/31 = 8,2 donc 8 nodes; cohérent avec la doc AKS (/24 = 8 nodes à 30 pods).

Tally: claims=8 ERROR=3 OUTDATED=0 IMPRECISE=3
