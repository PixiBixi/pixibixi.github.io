---
article: docs/linux/shell/tips_zsh.md
checked: '2026-11-29'
commit: d0ec79a597fa9dc11e74f92ed2194d6502ab70c3
sources:
- repo: zsh
  path: Doc/Zsh/builtins.yo
  lines: 113-128
  ref: origin/master
  commit: fcfdef8b62c7fda46565f850023a868a1ca2b847
unpinned: 0
---

# docs/linux/shell/tips_zsh.md

Article de 2 snippets, 4 claims. Les comportements sont corrects, 1 imprécision de vocabulaire.

| Severity | Line | Article | Actual |
|----------|------|---------|--------|
| IMPRECISE | docs/linux/shell/tips_zsh.md:19 | "Grace à cette option, si nous tapons le nom du fichier dans notre shell zsh, celui-ci sera ouvert via vim" | `alias -s` définit un suffix alias (un type d'alias, `-s` est le flag du builtin), pas une option de shell. Le texte est remplacé par `vim <fichier>` au parsing, avant l'exécution : ça marche aussi pour un fichier inexistant (vim le crée) ou avec un chemin (`./a.yml`), et pas seulement pour "le nom" nu. Source : `Doc/Zsh/builtins.yo:113-116 @ fcfdef8b` : "If the tt(-s) flag is present, define a suffix alias: if the command word on a command line is in the form `text.name`, where text is any non-empty string, it is replaced by the text `value text.name`". |

## Tests

- zsh 5.9 (arm64-apple-darwin25.0), `zsh -fic 'alias -s yml=echo; eval "./a.yml"; eval "a.yml"; eval "nofile.yml"'` : chaque commande est réécrite en `echo <mot>` (fichier non exécutable ou inexistant inclus). OK.
- `alias -s {yml,yaml}=echo` puis `alias -s` : affiche `yaml=echo` et `yml=echo`. L'expansion d'accolades du shell produit bien 2 associations. OK.
- Piège hors article (non reporté comme erreur) : l'alias est lu au parsing, donc défini dans le même `-c` que son usage il n'est pas appliqué ; dans un `.zshrc` ça ne pose pas de souci.
- Le claim "tout comme les astuces bash" n'est pas vérifiable en source (bash n'a pas d'équivalent des suffix aliases), pas de contradiction.

Tally: claims=4 ERROR=0 OUTDATED=0 IMPRECISE=1
