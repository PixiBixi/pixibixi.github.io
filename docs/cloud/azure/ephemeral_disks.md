---
description: Utiliser les disques éphémères Azure pour réduire les coûts sur les VMs Spot - configuration et contraintes
tags:
  - Azure
  - Disk
---

# EphemeralDisks : comment faire ?

Les EphemeralDisks sur Azure peuvent être pratiques pour économiser de l'argent sur les VMs Spots.

Attention, tous les SKU ne sont pas compatibles avec les EphemeralDisks, et ça change d'une génération à l'autre. Pour savoir si votre gamme l'est, on lit la capability `EphemeralOSDiskSupported` de chaque SKU :

```bash
az vm list-skus --location westeurope --size d4as
      {
        "name": "EphemeralOSDiskSupported",
        "value": "False"
      },
```

Le filtre `--size d4as` renvoie plusieurs SKU, un bloc par génération : ici `Standard_D4as_v4` est compatible (`True`), alors que les v5, v6 et v7 ne le sont pas (`False`). L'extrait ci-dessus est celui de la v5.

Pas de règle sur le nom du gabarit : un `d` n'est ni nécessaire (`Standard_D4s_v3` est compatible), ni suffisant (`Standard_E4d_v4` ne l'est pas). Seule la capability fait foi. Par exemple pour les d4ads, compatibles en v5, v6 et v7 :

```bash
az vm list-skus --location westeurope --size d4ads_v5
      {
        "name": "EphemeralOSDiskSupported",
        "value": "True"
      },
```
