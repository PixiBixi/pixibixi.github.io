---
article: docs/linux/advanced/troubleshooting_grub.md
checked: '2026-11-29'
commit: bed433ee0403ca8bc699460508128ccb0f4d28a6
sources:
- repo: gnu-grub
  path: NEWS
  lines: 44-56
  ref: origin/master
  commit: b07cc37ca64fe99260884e7325abc333374e098b
- repo: gnu-grub
  path: util/grub-mkconfig.in
  lines: 39-94, 144, 261-264
  ref: origin/master
  commit: b07cc37ca64fe99260884e7325abc333374e098b
- repo: gnu-grub
  path: util/grub-install.c
  lines: 199-214, 269-296, 1013-1016, 1110, 1143-1165, 1955
  ref: origin/master
  commit: b07cc37ca64fe99260884e7325abc333374e098b
- repo: gnu-grub
  path: grub-core/boot/i386/pc/boot.S
  lines: 481-485
  ref: origin/master
  commit: b07cc37ca64fe99260884e7325abc333374e098b
unpinned: 2
---

# docs/linux/advanced/troubleshooting_grub.md

Article daté du 2022-06-06 (premier commit). Releases GRUB depuis : 2.12 (2023) et 2.14 (2025), leurs NEWS ne touchent aucune affirmation de l'article (os-prober, device.map, grub-install inchangés).

| Severity | Line | Article | Actual |
|---|---|---|---|
| IMPRECISE | docs/linux/advanced/troubleshooting_grub.md:13 | "sur RHEL et dérivés, on utilise `grub2-mkconfig -o /boot/grub2/grub.cfg` et `grub2-install`" | Le chemin dépend de la version et du mode : sur RHEL 8 en UEFI le grub.cfg est sous `/boot/efi/EFI/redhat/`, et `grub2-install` en UEFI écrase le shim signé (déconseillé par Red Hat). Source missing (hors dépôt GRUB, doc Red Hat non lue localement) : non validé. |
| IMPRECISE | docs/linux/advanced/troubleshooting_grub.md:78 | "`grub-install` échoue en UEFI sur `EFI variables are not supported on this system`" | Ce message n'existe pas dans le source GRUB (`git grep "EFI variables are not supported"` sur origin/master : aucun résultat). Il vient très probablement d'`efibootmgr`, appelé par `grub-install`. Source missing, non validé. La mécanique (`--rbind /sys` embarque `/sys/firmware/efi/efivars`) est cohérente avec `grub-core/osdep/linux/platform.c:105` (`/sys/firmware/efi`). |

Claims vérifiés et exacts (sources lues) :

- `GRUB_DISABLE_OS_PROBER` vaut `true` si absent, désactivé par défaut depuis 2.06 : `util/grub-mkconfig.in:144` `GRUB_DISABLE_OS_PROBER="true"` ; `NEWS:53` "* Disable the os-prober by default." sous "New in 2.06:".
- `grub-mkconfig` sans `-o` écrit sur stdout, sans rien écrire : `util/grub-mkconfig.in:60` "output generated config to FILE [default=stdout]" ; `:261-264` redirection seulement si `grub_cfg` non vide.
- `/usr/sbin/grub-mkconfig` est un script shell, donc `bash -x` fonctionne : `util/grub-mkconfig.in:1` `#! /bin/sh`.
- `--recheck` supprime le device.map : `util/grub-install.c:270` "delete device map if it already exists" ; `:1015-1016` `grub_util_unlink (device_map)`.
- Message `cannot find a GRUB drive for %s.  Check your device.map` : `util/grub-install.c:1110`.
- `--removable` : installe sous `/EFI/BOOT/BOOTX64.EFI` en x86_64-efi, sans NVRAM : `util/grub-install.c:1143-1165` (`efi_distributor = "BOOT"`, `efi_file = "BOOTX64.EFI"`), `:1955` `if (!removable && update_nvram)`.
- `--no-nvram` : `util/grub-install.c:278-280` "don't update the `boot-device'/`Boot*' NVRAM variables."
- `grub-install` n'a pas de dry-run : aucune option `dry` dans `util/grub-install.c`.
- `boot.img` contient la chaîne `GRUB` (test `dd | grep -a -c GRUB`) : `grub-core/boot/i386/pc/boot.S:481` `notification_string: .asciz "GRUB "`.
- Noms de partitions `(hd0,msdos1)` / `(hd0,gpt1)` / `(hd0,1)` : `docs/grub.texi:531` `(hd0,msdos1)/vmlinuz`, `:991` `set root=(hd0,1)`.
- `efibootmgr -v` et `efibootmgr -b 0002 -B` (delete) : syntaxe standard efibootmgr, non lue dans les sources (clone absent), cohérente avec l'usage connu.
- Live à booter en UEFI pour écrire la NVRAM : cohérent avec `util/grub-install.c:1955` (mise à jour NVRAM conditionnée à `update_nvram`) et `is_efi_system()` qui teste `/sys/firmware/efi`.

## Tests

- Conteneur `debian:bookworm` pour installer grub-pc-bin/efibootmgr et lancer `grub-install --help`, `grub-mkconfig`, `efibootmgr -v` : échec, `apt` ne trouve pas les paquets (pas de réseau/miroir dans le conteneur). Test non exécuté, remplacé par la lecture du source.
- `git fetch` puis `git show origin/master:<path>` sur `~/Documents/work/src/gnu-grub` (HEAD b07cc37c, tags récents grub-2.14, 2.12).
- Fences `bash`/`grub`/`text` non exécutables sans disque ni firmware ; non lancées. Les fences yaml/json : aucune.

Tally: claims=30 ERROR=0 OUTDATED=0 IMPRECISE=2
