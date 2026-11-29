---
article: docs/linux/misc/convert_bin_to_iso.md
checked: '2026-11-29'
commit: 2b194b7fc5c38530f1305be50b9921f5a7fee9e3
sources: []
unpinned: 14
---

# docs/linux/misc/convert_bin_to_iso.md

Aucun clone local d'iat, bchunk, ccd2iso ni hdiutil (iat, bchunk et ccd2iso sont des paquets Debian/Ubuntu, hdiutil est propriétaire). Les vérifications reposent sur l'exécution réelle (debian:trixie arm64 en conteneur, hdiutil local macOS), donc `sources` est vide et les affirmations non exécutables sont comptées dans `unpinned`.

| Severity | Line | Article | Actual |
|---|---|---|---|
| ERROR | docs/linux/misc/convert_bin_to_iso.md:33 | `iat source.bin source.iso` | La syntaxe positionnelle ne marche pas. Run sur iat 0.1.7 (trixie) : `iat image.bin out1.iso` affiche `Run iat --help to see the list of options.` et sort en rc=255, aucune ISO créée. La forme valide est `iat -i source.bin -o source.iso --iso` (`Usage: iat -i [option]`, `-o, --output=image output`, `--iso  Create ISO9660 image`). Avec `-i`/`-o` mais sans `--iso`, rien n'est converti non plus à coup sûr : à vérifier, seule la forme avec `--iso` a été exécutée sur une image 2352 (ISO 9660 produite, `file` confirme). |
| ERROR | docs/linux/misc/convert_bin_to_iso.md:89 | `hdiutil convert image.bin -format UDTO -o image` puis `mv image.cdr image.iso` | `hdiutil` refuse les `.bin` : exécuté sur macOS local, sur une image ISO 9660 nommée `image.bin` ET sur une image brute MODE1/2352 `raw.bin`, les deux donnent `hdiutil: convert failed - image not recognised`. Le même contenu en `.iso` passe (`created: .../image.cdr`, `file` : `ISO 9660 CD-ROM filesystem data`). Il faut renommer en `.iso` ou `.cdr` d'abord, et pour une image brute 2352 la commande ne fonctionne pas telle quelle. L'article dit "fait la conversion nativement", faux pour un `.bin`. |
| ERROR | docs/linux/misc/convert_bin_to_iso.md:66 | `apt install ccd2iso` | Le paquet n'existe pas dans Debian trixie : `apt-cache policy ccd2iso` ne renvoie aucun candidat. Il existe sous Ubuntu 24.04 (`Candidate: 0.3-7build1`). Sur Debian, il faut compiler depuis les sources. Le même `apt install iat` existe sur Debian (0.1.7-1) et Ubuntu 24.04 (0.1.3-7.1, universe). |
| IMPRECISE | docs/linux/misc/convert_bin_to_iso.md:19 | "un simple renommage suffit" si `file` répond `ISO 9660 CD-ROM filesystem data` | Confirmé : `file image.bin` sur un ISO renommé répond `image.bin: ISO 9660 CD-ROM filesystem data 'CDROM'`. Mais c'est le contraire pour une image brute 2352 : `file` répond bien `raw.bin: data`, cohérent avec la ligne 25. Note : `iat` lui-même le détecte (`Warning : ISO iso9660 Image found, convertion not required`, aucune sortie créée). Rien à corriger, comportement utile à signaler. |
| IMPRECISE | docs/linux/misc/convert_bin_to_iso.md:29 | "`iat` ... gère `.bin`, `.mdf`, `.img`, `.nrg`" | Source missing : la man page (`/usr/share/man/man1/iat.1.gz`) liste des modes (MODE1/2048, MODE1/2368, MODE1/2352, MODE1/2448, MODE2/2336, MODE2/2352), pas des extensions. `.bin` confirmé par run, `.mdf`/`.img`/`.nrg` non testés. Non validé. |
| IMPRECISE | docs/linux/misc/convert_bin_to_iso.md:40 | "`iat` sort une ISO tronquée à la première piste" sur un CD multi-pistes | Source missing : non reproduit, aucune image multi-piste avec pistes audio construite. Affirmation non validée (la man page dit seulement que les formats compressés et l'audio ne sont pas supportés). |
| IMPRECISE | docs/linux/misc/convert_bin_to_iso.md:47 | "`sortie01.iso` pour la piste de données et un `.cdr` par piste audio ... PCM brut" | `sortie01.iso` confirmé (bchunk 1.2.2, piste MODE1/2352 : `1: sortie01.iso`, `file` : ISO 9660). `.cdr` pour l'audio non exécuté faute d'image audio ; `bchunk` propose aussi `-w  Output audio files in WAV format`, ce qui évite l'étape `ffmpeg` : utile à mentionner. |
| IMPRECISE | docs/linux/misc/convert_bin_to_iso.md:50 | `ffmpeg -f s16le -ar 44100 -ac 2 -i sortie02.cdr piste02.wav` | La commande tourne (rc=0, WAV produit sur un `.cdr` de test). Le cas réel est non testé : l'ordre des octets d'un `.cdr` bchunk (little-endian par défaut, l'option `-s` de bchunk inverse) n'est pas vérifié, `s16le` peut donner du bruit selon la source. |
| IMPRECISE | docs/linux/misc/convert_bin_to_iso.md:55 | Cue fait main `TRACK 01 MODE1/2352` pour "une image de données simple" | Fonctionne pour un MODE1/2352 : `bchunk raw.bin raw.cue sortie` a produit `sortie01.iso` valide. Pour un `.bin` en MODE2/2352 (PSX, CD-i), le mode doit être `MODE2/2352`, non précisé. |
| IMPRECISE | docs/linux/misc/convert_bin_to_iso.md:63 | "CloneCD ... ni `iat` ni `bchunk` ne donnent un résultat correct" | Source missing : non testé (pas d'image CloneCD disponible), et `ccd2iso image.img image.iso` non exécuté (paquet indisponible sur trixie). Non validé. |
| IMPRECISE | docs/linux/misc/convert_bin_to_iso.md:75 | `mount -o loop,ro image.iso /mnt/iso` | Syntaxe standard `mount(8)`. Le test en conteneur a échoué (`failed to setup loop device`) faute de périphérique loop, limite d'environnement et non du wiki. Message `wrong fs type, bad option, bad superblock` (ligne 81) non reproduit. |

## Tests

- docker `debian:trixie` (arm64) : `apt install iat bchunk file genisoimage` OK ; `apt-cache policy ccd2iso` vide ; `apt install iat bchunk ccd2iso` échoue (rc=100) à cause de ccd2iso.
- docker `ubuntu:24.04` : `ccd2iso` candidat `0.3-7build1`, `iat` `0.1.3-7.1`.
- ISO réelle (`genisoimage`) copiée en `image.bin` : `file` répond `ISO 9660 CD-ROM filesystem data 'CDROM'` ; `iat image.bin out1.iso` rc=255 ; `iat -i image.bin -o out2.iso --iso` rc=0 mais `convertion not required`, pas de sortie.
- Image brute MODE1/2352 construite par script perl : `file` répond `data` ; `iat -i raw.bin -o raw_iat.iso --iso` produit une ISO 9660 valide (`RAW Block :2352`) ; `bchunk raw.bin raw.cue sortie` produit `sortie01.iso` valide.
- `ffmpeg -f s16le -ar 44100 -ac 2` sur un `.cdr` factice : rc=0, WAV créé.
- `mount -o loop,ro` : échec en conteneur (pas de loop device), non concluant.
- macOS local : `hdiutil convert image.bin -format UDTO` et `hdiutil convert raw.bin ...` : `image not recognised` ; `hdiutil convert real.iso -format UDTO -o image` : OK, `image.cdr` ISO 9660.
- Freshness : iat dernière version Debian 0.1.7 (man page août 2009), outil abandonné ; non sourcé davantage (pas de clone).
- `Mount-DiskImage` / `Dismount-DiskImage` (lignes 99-100) : non exécutable (pas de Windows), syntaxe standard connue, non validée ; le lien `mount_iso.md` existe dans le dossier.

Tally: claims=14 ERROR=3 OUTDATED=0 IMPRECISE=8
