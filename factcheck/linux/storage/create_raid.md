---
article: docs/linux/storage/create_raid.md
checked: '2026-11-29'
commit: 83e13c1c2aced8025acfc54ad45e62216081b59c
sources:
- repo: mdadm
  path: Grow.c
  lines: 1311-1356, 1566-1570, 2776-2781, 2905-2914
  ref: origin/HEAD (mdadm-4.6-143-g2a52d0b)
  commit: 2a52d0baa827e8b8c9249db6991a267bec018dc2
- repo: mdadm
  path: Create.c
  lines: '82'
  ref: origin/HEAD
  commit: 2a52d0baa827e8b8c9249db6991a267bec018dc2
- repo: mdadm
  path: mdadm.8.in
  lines: 340-355, 658, 1590-1600
  ref: origin/HEAD
  commit: 2a52d0baa827e8b8c9249db6991a267bec018dc2
- repo: mdadm
  path: Makefile
  lines: 90-99
  ref: origin/HEAD
  commit: 2a52d0baa827e8b8c9249db6991a267bec018dc2
- repo: mdadm
  path: Manage.c
  lines: '261'
  ref: origin/HEAD
  commit: 2a52d0baa827e8b8c9249db6991a267bec018dc2
unpinned: 4
---

# docs/linux/storage/create_raid.md

Article daté du 2026-02-21 (premier commit). Les claims de comportement et de versions sont confirmées par le code d'mdadm. Aucune erreur factuelle, 3 formulations imprécises.

| Severity | Line | Article | Actual |
|---|---|---|---|
| IMPRECISE | docs/linux/storage/create_raid.md:53 | "on a les performances d'un RAID0 et la moitié de la capacité" | Vrai en lecture, pas en écriture : avec `n2` chaque bloc est écrit 2 fois, donc le débit d'écriture est celui d'un RAID0 de 2 disques, pas de 4. Défaut `n2` confirmé : `Create.c:82: layout = 0x102; /* near=2, far=1 */` et `mdadm.8.in:658: The default is 'n2'.` Source missing pour la comparaison de performances (aucune citation upstream, non validée). |
| IMPRECISE | docs/linux/storage/create_raid.md:99 | "on retire son entrée de `/etc/fstab` et de `/etc/mdadm/mdadm.conf`, sinon `--stop` échoue sur un array occupé" | Seul le démontage (array occupé) fait échouer `--stop` : `Manage.c:261: pr_err("failed to completely stop %s: Device is busy\n",`. Les entrées fstab/mdadm.conf n'empêchent pas le `--stop`, elles évitent la réapparition au boot. La phrase lie à tort la cause à l'échec de `--stop`. |
| IMPRECISE | docs/linux/storage/create_raid.md:82-86 | Conversion RAID1 vers RAID5 par 2 `--grow` | Condition non dite : si l'array RAID1 porte un bitmap interne, le changement de shape peut être refusé : `Grow.c:2781: Bitmap must be removed before shape can be changed` (sur EBUSY avec `MD_SB_BITMAP_PRESENT`). Non reproduit (pas de module `md_mod` dans le noyau OrbStack), donc non validé : à confirmer, `mdadm --grow /dev/md/mirror --bitmap=none` avant le premier `--grow` si ça bloque. |

Claims vérifiées sans écart :

- `Grow.c:1312-1314` : `/* RAID1 can convert to RAID1 with different disks, or raid5 with 2 disks, or raid0 with 1 disk */` et `Grow.c:1347-1348` : `if (info->array.raid_disks != 2 && info->new_level == 5) return "Can only convert a 2-device array to RAID5";` : "possible seulement depuis un RAID1 à 2 disques" et "RAID5 à 2 disques" OK.
- Métadonnées par défaut 1.2, superblock à 4K du début : `Makefile:97: DEFAULT_METADATA=1.2` et `mdadm.8.in:352-353: ... or 4K from the start (for 1.2).` OK. 1.0 en fin de disque, 0.90 en fin de disque : OK.
- Resync checkpointé et reprenable avec 1.x : `mdadm.8.in:347-348: a recovery operation can be checkpointed and restarted.` OK.
- `--assemble --run` démarre un array partiel en mode dégradé : `mdadm.8.in:1599-1600: to start the array in degraded mode.` OK.
- RAID5 sans spare (parité répartie), spare via `--spare-devices=1` : OK.
- RAID10 mdadm niveau unique, survit à 2 disques s'ils ne portent pas les mêmes copies (n2, 4 disques, paires adjacentes) : OK.
- Freshness (mdadm 4.6-143 en HEAD) : rien de livré depuis février qui contredise un claim. A noter : mdadm récent ajoute un bitmap `llbitmap` (commit c04cfbf), sans impact sur les commandes de l'article.

## Tests

- Clone mdadm : `git fetch` puis lecture de `origin/HEAD` (2a52d0baa827e8b8c9249db6991a267bec018dc2), sans checkout.
- Snippets : tentative dans `docker run --rm --privileged debian:stable-slim` (mdadm + loop devices, script `/private/tmp/claude-503/-Users-jeremy-Documents-perso-git-pixibixi-github-io/e8c9ab85-17fa-4b17-b560-c53b7b061d6d/scratchpad/work/create_raid/t.sh`). Résultat : échec, `modprobe: FATAL: Module md_mod not found ... orbstack` : le noyau OrbStack n'a pas md. Aucune commande du lot (create, grow, assemble --run, stop, zero-superblock, RAID10) n'a pu être exécutée, vérifications faites par lecture du code uniquement.
- Blocs `yaml`/`json` : aucun dans l'article.

Tally: claims=22 ERROR=0 OUTDATED=0 IMPRECISE=3
