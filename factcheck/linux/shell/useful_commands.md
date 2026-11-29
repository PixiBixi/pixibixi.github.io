---
article: docs/linux/shell/useful_commands.md
checked: '2026-11-29'
commit: 84ebcad2fe7a194b0b19de0bc0b299a8deae3e72
sources:
- repo: mysql-mysql-server
  path: scripts/mysqldumpslow.pl.in
  lines: 43-44, 158-160, 194
  ref: origin/trunk
  commit: 4573da3722ad8cb3395b032b06f990226dd2db4d
- repo: exim
  path: src/src/utils/exiqgrep.src
  lines: 33-35, 67, 112
  ref: origin/master
  commit: 13835a3c1e057efad7da269c0f93bf2eac850205
- repo: systemd-systemd
  path: man/systemctl.xml
  lines: 2901-2907
  ref: origin/main
  commit: a28ccc33c51c9e2bc1d76eb4cf3053aeb0864252
- repo: sysstat
  path: man/iostat.in
  lines: 9, 296-298
  ref: origin/master
  commit: f9f71c85c646662efc698a059f97d8afc019a9ea
- repo: varnish-cache
  path: include/tbl/vsl_tags.h
  lines: 292-294
  ref: origin/master
  commit: 0038dd19804fd92cd8bd4bfe92e5a515a57d5e8e
- repo: mdadm
  path: mdadm.8.in
  lines: 0 (speed_limit not documented there)
  ref: origin/main
  commit: 2a52d0baa827e8b8c9249db6991a267bec018dc2
unpinned: 4
---

# docs/linux/shell/useful_commands.md

Article sans date en front matter, commandes pour la plupart intemporelles. 38 claims extraits (flags, comportements, chemins, sorties d'exemple). Non sourcés dans un clone local (marqués "source missing", non validés): `crm_node --force -R`, `smartctl -d megaraid,N`, `dev.raid.speed_limit_min/max` (doc noyau, pas dans mdadm.8), `nmap --script ssl-enum-ciphers`, `gnutls-cli`/`openssl s_client`. Le comportement de ces commandes est connu mais pas relu dans le code.

| Severity | Line | Article | Actual |
|---|---|---|---|
| IMPRECISE | docs/linux/shell/useful_commands.md:210 | `mysqldumpslow -s c -r` (sous "Analyser le fichier mysql-slow") | `-r` inverse le tri: les requêtes les plus fréquentes sortent en dernier, pas en premier. Sans `-t N` et sans argument fichier, le script lit `*-slow.log` du datadir (`-h`, défaut `*`). Pour le top par fréquence: `mysqldumpslow -s c -t 10 mysql-slow.log`. `scripts/mysqldumpslow.pl.in:194 @ origin/trunk`: `-r           reverse the sort order (largest last instead of first)` |
| IMPRECISE | docs/linux/shell/useful_commands.md:223 | `exim -bp \| exiqgrep -i \| xargs exim -Mrm` | Le pipe `exim -bp` est inutile: `exiqgrep` ignore son stdin et lance lui-même `exim -bpu` (ou `-bp` avec `-a`). `exiqgrep -i \| xargs exim -Mrm` suffit. À noter que le défaut `-bpu` exclut les messages en cours de livraison. `src/src/utils/exiqgrep.src:112 @ origin/master`: `open(QUEUE,"$exim $eargs \|") or die("Error opening pipe: $!\n");` avec `my $eargs = '-bpu';` (l.35) |
| IMPRECISE | docs/linux/shell/useful_commands.md:232 | "Upgrade Debian full non-interactive" avec `apt-get ... upgrade` | `apt-get upgrade` n'installe ni ne supprime de paquets (nouvelles dépendances, changements de noyau retenus). Un upgrade "full" est `full-upgrade` (ou `dist-upgrade`). Titre trompeur: le lecteur croit tout mettre à jour. Source missing (apt non cloné), comportement lu dans `man apt-get`, non validé en code. |
| IMPRECISE | docs/linux/shell/useful_commands.md:112 | "Se rendre dans le BIOS directement au reboot" `systemctl reboot --firmware-setup` | Marche seulement si le firmware le supporte (UEFI avec `OsIndications`); sur un BIOS legacy la commande échoue. `man/systemctl.xml:2906 @ origin/main`: `Note that this functionality is not available on all systems.` |
| IMPRECISE | docs/linux/shell/useful_commands.md:69 | "Installe tous les packages 7.2 existants par les 7.3" (PHP 7.2 vers 7.3) | Versions en fin de vie depuis 2020 (7.2) et 2021 (7.3), absentes des dépôts Debian/Ubuntu actuels (hors Sury). Le pattern `s/php7\.2/php7.3/` marche mécaniquement, mais l'exemple ne dit pas qu'il vaut pour n'importe quelle paire de versions. Testé: `dpkg -l \| awk '/^ii +php7\.2/ {print $2}'` fonctionne (0 résultat sur Debian 12, normal). |
| IMPRECISE | docs/linux/shell/useful_commands.md:260-336 | Sorties `gnutls-cli`/`openssl s_client` sur google.com | Exemple daté: certificat `*.google.com` expirant le 2024-11-04 (`expires 2024-11-04`, `NotAfter: Nov  4 06:33:48 2024 GMT`), chaîne WR2 changée depuis. Valeur illustrative uniquement, pas une erreur de commande. Source missing (non rejoué sur un serveur réel). |

## Tests

Environnement: `docker run --rm debian:12` (bookworm), paquets installés depuis les dépôts Debian, timeouts 300-400 s.

- `tcpdump -d -i lo 'icmp6 and ip6[40] = 134'`: filtre compilé, BPF lit l'octet 54 (14 + 40) et compare à `0x86` (134). OK (pas de capture réelle de RA).
- `ping -6 -c1 ::1`: OK; `/usr/bin/ping6` existe dans iputils-ping Debian 12 (la remarque "n'est plus installé partout" est vraie ailleurs, pas ici).
- `iostat -N 1 1 -kx -h`: accepté, sortie humanisée (`390.5k`). OK avec sysstat de Debian 12. `-N` et `-h` confirmés dans `man/iostat.in` (origin/master).
- `dpkg-query -S "*/dig"`: renvoie `bind9-dnsutils: /usr/bin/dig`, identique à l'article. OK.
- `namei -o -m /usr/bin/dig`: format de colonnes conforme à l'exemple (hors prompt d'exemple fantaisiste). OK.
- `nice -n 19 ionice -c3 true`: OK.
- `fallocate -l 10G /tmp/t.img`: OK sur overlayfs.
- `getfacl -R . > p.facl && setfacl --restore=p.facl`: OK (à relancer depuis le même répertoire, chemins relatifs).
- `tail -n +1 /v/*` sous `sh -c`: affiche les en-têtes `==> fichier <==`, OK.
- `lvrename` présent (lvm2), `umount -f -l` et `mdadm --create ... --assume-clean`: syntaxes valides (non exécutées, pas de device); `--assume-clean` et `--assemble --force` existent dans mdadm. `sysctl dev.raid` indisponible en conteneur: non validé.
- `exiqgrep -i` avec stdin factice: tourne sans lire stdin (conforme à `exiqgrep.src:112`).
- `sslyze --early_data` (sslyze 7.0.0 via pip): option présente, "Test a server for TLS 1.3 early data support." OK.
- Varnish 7.1.1 (Debian 12): `varnishlog -g request -q 'VCL_call eq "MISS" or VCL_call eq "PASS"' -i Begin,ReqURL,Link,BereqURL` sur un `GET /` (MISS puis HIT) et un `POST /x` (PASS): le MISS et le PASS sortent, le HIT est filtré, les tags affichés sont bien ceux de `-i`. OK.
- `mysqldumpslow`: non exécuté, comportement de `-r` lu dans `scripts/mysqldumpslow.pl.in:158-160` (`@sorted = reverse @sorted if $opt{r};`).
- Fraîcheur: pas de release à lire pour la plupart (outils standard); sslyze 7.0.0 conserve `--early_data`, varnish/mdadm/systemd sans changement touchant les commandes.
- Exemple LVM (l.252-257): timestamps `1633118488` = 2021-10-01 20:01:28 UTC et `1633161982` = 2021-10-02 08:06:22 UTC (l'article affiche 10:06:22, soit CEST): fuseaux mélangés dans la sortie d'exemple, sans impact sur la commande.

Tally: claims=38 ERROR=0 OUTDATED=0 IMPRECISE=6
