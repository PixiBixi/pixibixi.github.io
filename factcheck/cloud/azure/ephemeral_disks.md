---
article: docs/cloud/azure/ephemeral_disks.md
checked: '2026-11-29'
commit: c4d2798b3bf6e4cd030328ca390e3759957fd2a1
sources: []
unpinned: 6
---

# docs/cloud/azure/ephemeral_disks.md

Article daté du 2025-08-13 (premier commit). Les sources sont des sorties réelles de `az vm list-skus --location westeurope --resource-type virtualMachines` (fichier de travail `skus.json` dans le scratchpad). Aucun dépôt upstream n'est en cause, d'où `commit: n/a`.

| Severity | Line | Article | Actual |
|---|---|---|---|
| ERROR | docs/cloud/azure/ephemeral_disks.md:22 | "Ici, notre gamme n'est pas compatible." (après `--size d4as`, `EphemeralOSDiskSupported` = `False`) | Le filtre `--size d4as` renvoie 4 SKU, pas un seul : `Standard_D4as_v4 True`, `Standard_D4as_v5 False`, `Standard_D4as_v6 False`, `Standard_D4as_v7 False`. La gamme `das` n'est donc pas incompatible : la v4 l'est (`MaxResourceVolumeMB` 32768, ephemeral via disque temp). L'extrait montre un seul bloc `False` alors qu'une vraie sortie mélange `True` et `False`. Quote : `Standard_D4as_v4 True 32768` (sortie du run). |
| ERROR | docs/cloud/azure/ephemeral_disks.md:24 | "Les gammes compatibles contiennent un d dans leur gabarit, par exemple les d4a**d*s (quelque soit la génération)" | Faux dans les 2 sens. Contre-exemples sans `d` compatibles : `Standard_D4s_v3 True`, `Standard_D4as_v4 True`, `Standard_D4a_v4 True`, `Standard_D16s_v3 True` (ephemeral sur le cache, pas besoin de disque temp local). Contre-exemples avec `d` incompatibles : `Standard_E4d_v4`, `E8d_v4`, `E16d_v4`, `E64d_v4` (`False`). Le seul critère fiable est la capability `EphemeralOSDiskSupported` du SKU, à lire dans la sortie. |
| IMPRECISE | docs/cloud/azure/ephemeral_disks.md:24 | "(quelque soit la génération)" | Vrai pour `D4ads` v5, v6, v7 (`True`) mais seulement parce que c'est le cas de cette famille. Pour d'autres familles la réponse change selon la génération (`D4as` : v4 `True`, v5+ `False` ; `D4s` : v3 `True`, v4+ `False`). Quote : `Standard_D4s_v3 True`, `Standard_D4s_v4 False`. |
| IMPRECISE | docs/cloud/azure/ephemeral_disks.md:26 | `az vm list-skus --location westeurope --size d4ads_v5` : `True` | Exact (`Standard_D4ads_v5 True 153600`). Les `D4ads_v6` et `v7` sont `True` avec `MaxResourceVolumeMB` 0 : ephemeral sur NVMe local, pas sur disque temp, ce qui change l'emplacement du placement (`CacheDisk` vs `NvmeDisk`), non couvert. Non source: "source missing" pour la politique de placement. |
| IMPRECISE | docs/cloud/azure/ephemeral_disks.md:10 | "pratiques pour économiser de l'argent sur les VMs Spots" | Non validé : pas de source dans l'article ni de chiffre. L'économie (pas de coût de disque managé) est plausible mais source missing. Aucun lien entre ephemeral et Spot n'est établi ; ephemeral fonctionne aussi hors Spot. |

## Tests

- `az vm list-skus --location westeurope --resource-type virtualMachines -o json` : 4,3 Mo, filtré avec `jq` sur `EphemeralOSDiskSupported` et `MaxResourceVolumeMB`. Résultats ci-dessus.
- `az vm list-skus --location westeurope --size d4as` rejoué tel que dans l'article : 4 SKU (`D4as_v4 True`, `v5/v6/v7 False`), donc l'extrait de l'article est tronqué et trompeur.
- `--size d4ads_v5` : `True`, conforme.
- Recherche systématique de SKU `Standard_<famille><n>...d...` avec `EphemeralOSDiskSupported` différent de `True` : trouvé `Standard_E2d_v4` à `E64d_v4`. Recherche de SKU sans `d` avec `True` : trouvé `D2s_v3`, `D4as_v4`, `D4a_v4`, etc.
- Freshness : régions autres que westeurope non testées ; la liste des SKU évolue (v6 et v7 ephemeral sur NVMe).

Tally: claims=5 ERROR=2 OUTDATED=0 IMPRECISE=3
