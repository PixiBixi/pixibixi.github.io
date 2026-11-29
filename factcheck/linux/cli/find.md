---
article: docs/linux/cli/find.md
checked: '2026-11-29'
commit: 3a5f51e705bf4191d59131d74762071b496070ab
sources: []
unpinned: 1
---

# docs/linux/cli/find.md

Article daté du 2022-06-06 (premier commit). `tested_with: GNU findutils 4.11` : le tag v4.11.0 existe (2026-07-11), le badge est cohérent. Les comportements ont été exécutés dans un conteneur `debian:bookworm` (GNU find 4.9.0) et le NEWS 4.11.0 ne touche aucune des affirmations (changements : `-mount`, `-execdir`/`-okdir`, `-regex`, `-exec foo Z{} +`).

| Severity | Line | Article | Actual |
|---|---|---|---|
| IMPRECISE | docs/linux/cli/find.md:46 | "Cherche dans le répertoire courant n'importe quel type de document dont le nom ne finit **pas** par log" | La sortie de `find . -maxdepth 1 -not -name '*log'` contient aussi `.` lui-même (le répertoire de départ, dont le nom `.` ne finit pas par log). Constaté : `.`, `./d`, `./e`, `./foo.c`, `./x.sh`, `./.hid`, `./POWER.LOG`. Le lecteur fait la bonne chose, d'où IMPRECISE. |
| IMPRECISE | docs/linux/cli/find.md:28 | "un fichier se nommant power.log" | `-iname` sans `-type f` matche aussi un dossier nommé `power.log` (le même exemple, ligne 37, dit bien "fichiers/dossiers"). Formulation floue, sans conséquence. |

## Tests

Conteneur `docker run --rm debian:bookworm` (find 4.9.0), script dans `/private/tmp/claude-503/-Users-jeremy-Documents-perso-git-pixibixi-github-io/e8c9ab85-17fa-4b17-b560-c53b7b061d6d/scratchpad/work/linux__cli__find/t.sh`. Tous les résultats ci-dessous confirment l'article sauf les 2 lignes du tableau.

- Glob non quoté, 2 fichiers `.log` : `find: paths must precede expression:`b.log'` (confirmé). Avec 1 seul fichier : ne trouve que `./a.log` (confirmé).
- `find -name x` sans chemin : GNU l'accepte ; `/usr/bin/find` de macOS répond `find: illegal option -- n` (confirmé).
- `-iname power.log` : `./power.log` et `./POWER.LOG`. `-type f -name '.*'` : `./.hid`. `\( -name '*.c' -o -name '*.sh' \)` : `./foo.c`, `./x.sh`.
- `-mtime` : fichier de 50 h matche `-mtime +1`, fichier de 30 h ne matche pas (donc "au moins 48 h") ; le fichier de 30 h matche `-mtime -2` (confirmé).
- `-size -1M` : ne retourne que le fichier de 0 octet, pas celui de 1 octet ni celui de 1048576 octets (confirmé). `-size -1048576c` retourne les fichiers de 0 et 1 octet (confirmé). `-size +1` sans suffixe : fichier de 600 octets trouvé, donc blocs de 512 (confirmé). `-size +10k -type d` : vide.
- `-exec rm {} \;` sur un dossier : `rm: cannot remove 'report/logdir': Is a directory` (confirmé). `';'` quoté fonctionne. Sans terminateur : `find: missing argument to`-exec'` (confirmé).
- `-delete` sur dossier non vide : `find: cannot delete 'r2/logd': Directory not empty`, rc=1 (confirmé). `find r3 -delete -name '*log*'` supprime tout, `r3` disparaît y compris (confirmé, car `-delete` implique `-depth` et traite les enfants avant le parent).
- `-exec wc {} +` : un seul appel, `total` affiché. `-exec wc {} -l +` : `missing argument to -exec` (confirmé, `{}` doit précéder `+`).
- `-print0 | xargs -0 ls -l` avec un nom contenant un retour à la ligne : traité en un seul fichier (confirmé).
- Clone `~/Documents/work/src/findutils` (tag v4.11.0, NEWS lu) : aucun changement de comportement sur les claims.

Tally: claims=24 ERROR=0 OUTDATED=0 IMPRECISE=2
