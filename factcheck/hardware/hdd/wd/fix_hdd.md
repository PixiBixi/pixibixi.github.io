---
article: docs/hardware/hdd/wd/fix_hdd.md
checked: '2026-11-29'
commit: d23fe81290abb6a607ac4b1170cf5356d40fc7dd
sources: []
unpinned: 4
---

# docs/hardware/hdd/wd/fix_hdd.md

Article daté du 2022-12-27 (premier commit). Aucun ledger existant.

| Severity | Line | Article | Actual |
|---|---|---|---|
| ERROR | docs/hardware/hdd/wd/fix_hdd.md:34 | "Repeter l'opération pour chaque disque dur, puis redémarrer." | Un reboot ne suffit pas, il faut couper l'alimentation du disque. Message de `idle3ctl` : "Please power cycle your drive off and on for the new setting to be taken into account. A reboot will not be enough!" (binaire `/usr/sbin/idle3ctl`, idle3-tools 0.9.1-7+b1). Page projet : "A power off/on cycle of the drive will still be mandatory for new settings to be taken into account." (<https://idle3-tools.sourceforge.net/>). Un lecteur qui redémarre seulement croit le timer désactivé alors que le disque garde l'ancienne valeur. |
| IMPRECISE | docs/hardware/hdd/wd/fix_hdd.md:8 | "comment prémunir le old_age prématuré" | `Old_age` est le type de l'attribut SMART (colonne `Type`), pas un état du disque. Le problème réel est l'attribut 193 `Load_Cycle_Count` qui explose : "leads to a dramatic increase of the Load Cycle Count value (SMART attribute #193)" (<https://idle3-tools.sourceforge.net/>). Pas de commande pour le constater (`smartctl -A /dev/sda \| grep "^193"`, seuil indicatif de la page : "If the Load cycle count exceeds 1000, you're probably affected"). |
| IMPRECISE | docs/hardware/hdd/wd/fix_hdd.md:10-12 | "technologie IntelliPark ... introduite dans les WD Green ainsi que les RED. Cette technologie défaillante provoque un vieillissement prématuré" | La page projet ne parle que des Green : "Modern Western Digital "Green" Drives include the Intellipark feature that stops the disk when not in use." Le défaut est le timer par défaut mal adapté à Linux/NAS : "the default timer setting is not perfect on linux/unix systems, including many NAS". Présence sur les Red : source missing, non validée. L'usure est celle des têtes via les cycles de parking, pas la technologie en soi. |
| IMPRECISE | docs/hardware/hdd/wd/fix_hdd.md:22-26 | "voir l'état du IntelliPark : `idle3ctl -g /dev/sda`" | Commande et flag corrects (`-g : get raw idle3 timer value`). Sortie réelle selon les chaînes du binaire : "Idle3 timer is disabled" ou "Idle3 timer set to %.1fs (0x%02x)". Le "différent de disabled" de l'article colle. Compatibilité : "Compatibility with SATA-to-USB adapters is uncertain", non mentionné. |

Vérifiés sans écart : paquet `idle3-tools` dans Debian (candidate 0.9.1-7+b1), URL sourceforge valide (HTTP 200), flag `-d` "disable idle3 timer", usage `idle3ctl [options] device`.

## Tests

- `curl -sI https://idle3-tools.sourceforge.net/` : HTTP 200.
- `docker run --rm debian:stable` : `apt-cache policy idle3-tools` donne candidate 0.9.1-7+b1, `apt install idle3-tools` OK, `idle3ctl -h` liste `-g` et `-d` comme dans l'article.
- `idle3ctl -g /dev/sda` dans le conteneur : `open failed: No such file or directory` (pas de disque WD, sortie réelle non testable). Chaînes lues via `grep -a -o` sur le binaire.
- Clone `koitsu/idle3-tools` impossible (auth GitHub), sources lues via la page projet et le binaire Debian, donc 2 sources non épinglées sur un commit.

Tally: claims=9 ERROR=1 OUTDATED=0 IMPRECISE=3
