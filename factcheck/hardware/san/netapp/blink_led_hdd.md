---
article: docs/hardware/san/netapp/blink_led_hdd.md
checked: '2026-11-29'
commit: 715b3895a0a835143264a72a6d452ae5ee085978
sources: []
unpinned: 5
---

# docs/hardware/san/netapp/blink_led_hdd.md

Source Data ONTAP fermee (aucun clone local possible). Seules des sources web ont ete consultees, aucune ne documente la syntaxe 7-Mode exacte.

| Severity | Line | Article | Actual |
|---|---|---|---|
| IMPRECISE | docs/hardware/san/netapp/blink_led_hdd.md:14 | `sysconfig -r` | Commande 7-Mode uniquement. En clustered ONTAP, `sysconfig -r` ne passe que via `run -node <node> sysconfig -r` (cf. <https://kb.netapp.com/on-prem/ontap/OHW/OHW-KBs/No_LED_seen_on_installed_disk>). L'article ne dit pas pour quelle version il vaut. Source missing pour le sens exact de la sortie. |
| IMPRECISE | docs/hardware/san/netapp/blink_led_hdd.md:31 | `blink_on 0b.01.3` (apres `priv set advanced`) | Source missing: la syntaxe 7-Mode n'est confirmee que de facon indirecte (un fil communautaire evoque `blink_on 2b.18`, <https://community.netapp.com/t5/Microsoft-Virtualization-Discussions/Blink-disks/td-p/10260>). Non valide. En clustered ONTAP l'equivalent est `storage disk set-led` (<https://docs.netapp.com/us-en/ontap-cli/storage-disk-set-led.html>). Pas de commande pour eteindre (`blink_off`) ni retour a `priv set admin`. |
| IMPRECISE | docs/hardware/san/netapp/blink_led_hdd.md:20 | exemple de sortie `Broken disks` / `failed 0b.01.3 ...` | Sortie illustrative, non reproductible ici (source missing). Le bloc est tagge `bash` alors que c'est une sortie. |

## Tests

- Aucun snippet executable (CLI NetApp proprietaire, pas de conteneur possible).
- Recherche web : syntaxe 7-Mode `blink_on`/`priv set advanced` non confirmee par une source officielle.
- Freshness : 7-Mode est en fin de vie ; l'article ne le precise pas.

Tally: claims=5 ERROR=0 OUTDATED=0 IMPRECISE=3
