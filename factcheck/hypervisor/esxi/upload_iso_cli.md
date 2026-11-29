---
article: docs/hypervisor/esxi/upload_iso_cli.md
checked: '2026-11-29'
commit: 7ed31206f9e6255a33712be17426b127069cd2d7
sources: []
unpinned: 5
---

# docs/hypervisor/esxi/upload_iso_cli.md

Article court (3 etapes). Aucun code upstream ESXi n'est public (VMware/Broadcom, closed source), donc les claims sur le comportement de `wget` sur ESXi restent non sources. Sources non epinglees : 5.

| Severity | Line | Article | Actual |
|---|---|---|---|
| ERROR | docs/hypervisor/esxi/upload_iso_cli.md:26 | `wget http://ftp.rezopole.net/centos/7.7.1908/isos/x86_64/CentOS-7-x86_64-NetInstall-1908.iso` | Le lien d'exemple n'est pas joignable depuis ici : `curl -sI` sur `ftp.rezopole.net` (http et https) expire (code 000 apres 15 s), alors que le DNS resout (`mirrors.rezopole.net.` / `77.95.64.41`). CentOS 7 est EOL (30 juin 2024) et les mirrors ont retire les anciennes releases ; la copie archivee existe sur `https://vault.centos.org/7.7.1908/isos/x86_64/CentOS-7-x86_64-NetInstall-1908.iso` (HTTP 200 verifie). Un lecteur qui copie la commande risque un echec. Le port de l'URL du mirror est non confirme (timeout, pas un 404). |
| ERROR | docs/hypervisor/esxi/upload_iso_cli.md:25-27 | Etape 3 : `[root@sd-138937:/vmfs/volumes] wget ...` apres "Une fois choisis le datastore" | Aucune etape ne fait `cd` dans le datastore choisi. Le prompt de l'etape 2 est `[root@sd-138937:~]` et celui de l'etape 3 est `/vmfs/volumes` : `wget` telecharge dans le repertoire courant, donc l'ISO atterrit dans `/vmfs/volumes` (pseudo-fs, pas un datastore) et non dans le datastore. Il manque un `cd /vmfs/volumes/<datastore>` (source missing : comportement standard de wget BusyBox, non verifie sur un ESXi reel). |
| IMPRECISE | docs/hypervisor/esxi/upload_iso_cli.md:12 | "activer l'acces a distance SSH" | Non indique comment (client web : Host > Actions > Services > Enable Secure Shell, ou DCUI > Troubleshooting Options). Source missing : pas de source publique lue. |
| IMPRECISE | docs/hypervisor/esxi/upload_iso_cli.md:18-21 | Sortie `ls /vmfs/volumes/` avec UUID et noms (`datastore1`, `SSD`) | Les noms (`datastore1`, `SSD`) sont des liens symboliques vers les UUID ; l'article ne le dit pas et le lecteur peut croire a des doublons. Source missing, non verifie sur un ESXi. |
| IMPRECISE | docs/hypervisor/esxi/upload_iso_cli.md:26 | `wget` avec une URL `http://` | Le `wget` d'ESXi est le client minimal ; le support HTTPS depend de la version d'ESXi et n'est pas mentionne alors que la plupart des mirrors actuels forcent HTTPS. Source missing : sans version d'ESXi (`tested_with` absent), le comportement n'est pas date. |

## Tests

- `curl -sI -m 15` sur l'URL de l'article (http) : code 000 (timeout). Meme resultat sur `http://ftp.rezopole.net/centos/` et en https.
- `dig +short ftp.rezopole.net` : resout vers `mirrors.rezopole.net.` / `77.95.64.41`.
- `curl -sI https://vault.centos.org/7.7.1908/isos/x86_64/CentOS-7-x86_64-NetInstall-1908.iso` : HTTP 200.
- Snippets non executables dans un conteneur (ESXi shell, `/vmfs/volumes`). Pas de source upstream publique pour ESXi.
- Freshness : aucun repo local, ESXi propriétaire ; pas de pass de releases possible. CentOS 7 EOL date de la connaissance generale, non relue dans une source locale.

Tally: claims=5 ERROR=2 OUTDATED=0 IMPRECISE=3
