---
article: docs/ci-cd/github/cocogitto.md
checked: '2026-11-29'
commit: 7877d50a0b5ad1308b9646391e1c515311de6f2f
sources:
- repo: cocogitto
  path: crates/cocogitto/src/settings/mod.rs
  lines: 617-626
  ref: origin/main
  commit: 8cfddce66f6eece4e5f310565737cac030be8e63
- repo: cocogitto
  path: crates/cocogitto/src/conventional/changelog/serde.rs
  lines: 33-38
  ref: origin/main
  commit: 8cfddce66f6eece4e5f310565737cac030be8e63
- repo: cocogitto
  path: crates/cocogitto/src/conventional/changelog/mod.rs
  lines: 20-67
  ref: origin/main
  commit: 8cfddce66f6eece4e5f310565737cac030be8e63
- repo: cocogitto
  path: crates/cocogitto/src/command/bump/standard.rs
  lines: 17-21
  ref: origin/main
  commit: 8cfddce66f6eece4e5f310565737cac030be8e63
- repo: cocogitto
  path: crates/cocogitto/src/git/error.rs
  lines: '194'
  ref: origin/main
  commit: 8cfddce66f6eece4e5f310565737cac030be8e63
- repo: cocogitto-action
  path: action.yml
  lines: all
  ref: v3.11.0 c7a74f5406bab86da17da0f0e460a69f8219a68c
  commit: 52d0023b4396897f1815648e553db2ab8d782f3a
- repo: release-please
  path: README.md
  ref: origin/main
  commit: 6118ca3dab83e5b27643da3fbe7bc9ad6fadf7dd
- repo: dependabot-core
  path: common/lib/dependabot/pull_request_creator/pr_name_prefixer.rb
  lines: 280-300
  ref: origin/main
  commit: 198c21e0dba3c3e4961167abd15d240b2dc4cf68
- repo: renovate
  path: lib/config/options/index.ts
  lines: 2400-2404
  ref: origin/main
  commit: 5a7b4e78a55cae30eb67a7ff4dc26144aab73770
- repo: goreleaser
  path: cmd/release.go
  lines: '62'
  ref: origin/main
  commit: 72df2a650bc585bc000d4260fedee210b542d151
- repo: goreleaser-action
  path: action.yml
  ref: v7.2.3
  commit: f06c13b6b1a9625abc9e6e439d9c05a8f2190e94
unpinned: 12
---

# docs/ci-cd/github/cocogitto.md

Article non daté en front matter, versions citées : cog 7.0.0, cocogitto-action v4.2.0, état au 2026-10-23. Pas d'entrée dans `factcheck/`. Les `yaml` et `toml` fences ne sont pas revérifiés à la main hors comportement.

| Severity | Line | Article | Actual |
|---|---|---|---|
| ERROR | docs/ci-cd/github/cocogitto.md:334 | "Un type propre au projet n'a pas de titre par défaut et reste hors du CHANGELOG tant qu'on ne lui donne pas de `changelog_title`." | Faux : un type déclaré dans `[commit_types]` sans `changelog_title` apparaît dans le CHANGELOG sous un titre vide. Run avec cog 7.0.0 (`foo = { bump_patch = true }`, commit `foo: thing`) : le CHANGELOG contient `####` (heading vide) suivi de `- thing - (548653d...)`. Seul `omit_from_changelog = true` exclut un type. Source : `crates/cocogitto/src/conventional/commit.rs:28-29` `/// Do not display this commit type in changelogs.` `pub omit_from_changelog: Option<bool>,` et `crates/cocogitto/src/conventional/changelog/release.rs:81` `if !commit.should_omit() {`. Un type non déclaré est refusé par `cog check` : `Commit type`foo`not allowed`. |
| ERROR | docs/ci-cd/github/cocogitto.md:122 | "Le premier `cog bump --auto` sans tag produit `v0.1.0`." | Vrai seulement s'il y a un `feat:` dans l'historique. Sans tag, la base est `Tag::default()` (0.0.0) (`crates/cocogitto/src/command/bump/mod.rs:86-88` `Err(TagError::NoTag) => Tag::default(),`). Run cog 7.0.0 sur un repo vierge avec `chore: init` puis `fix: x` : `cog bump --auto` produit `v0.0.1` ; avec `feat: x` : `v0.1.0`. |
| ERROR | docs/ci-cd/github/cocogitto.md:266 | "L'action `docker/metadata-action` ne génère `latest` automatiquement que sur un push de tag Git ... Ce workflow ... doit donc écrire `type=raw,value=latest`." | Faux pour ce workflow : `type=semver,...,value=<tag>` traite la valeur même sur un push de branche et pose `latest` pour une version non prerelease (flavor `latest=auto`). `src/meta.ts:186-198` (procSemver) : `} else { vraw = this.setValue(handlebars.compile(tag.attrs['pattern'])(sver), tag); latest = true; }` puis `return Meta.setVersion(version, vraw, this.flavor.latest == 'auto' ? latest : this.flavor.latest == 'true');`. La garde d'entrée `if (!/^refs\/tags\//.test(this.context.ref) && tag.attrs['value'].length == 0) { return version; }` ne coupe pas quand `value` est renseigné. `latest` est ensuite émis par `generateTags` (`src/meta.ts:525` `if (this.version.latest) {`). La ligne `type=raw,value=latest` est donc redondante et, vu la ligne suivante, nocive (voir ligne 250). Lecture du code, workflow complet non exécuté (action non buildée localement). |
| ERROR | docs/ci-cd/github/cocogitto.md:250 | `type=raw,value=latest   # non généré automatiquement hors push de tag natif` | Un commentaire en fin de ligne dans l'input `tags` n'est pas retiré : il fait partie de la valeur. `src/context.ts:32` `tags: Util.getInputList('tags', {ignoreComma: true, comment: '#', commentNoInfix: true}),` : `commentNoInfix` limite les commentaires aux lignes entières. Test avec csv-parse 5.6.0 et 7.0.3 (version de `@docker/actions-toolkit`, `package.json` `"csv-parse": "^7.0.3"`) : l'enregistrement sort `["type=raw","value=latest   # non généré automatiquement hors push de tag natif"]`. Après `sanitizeTag` (`/[^a-zA-Z0-9._-]+/g` -> `-`, `src/meta.ts:659`) le tag poussé est `latest-non-g-n-r-automatiquement-hors-push-de-tag-natif`, tag parasite sur ghcr.io. Commentaire à mettre sur une ligne seule, ou à supprimer avec la ligne `raw`. |
| IMPRECISE | docs/ci-cd/github/cocogitto.md:27 | "CHANGELOG \| Format cog (`- - -`) \| Keep a Changelog" | Release-please n'annonce pas Keep a Changelog : sections `Features` / `Bug Fixes` issues des Conventional Commits (`src/strategies/java.ts:36-37` `{type: 'feat', section: 'Features'},` `{type: 'fix', section: 'Bug Fixes'},`). Aucune occurrence de "keep a changelog" dans `googleapis/release-please` @ 6118ca3dab83e5b27643da3fbe7bc9ad6fadf7dd. Source missing pour une affirmation inverse. |
| IMPRECISE | docs/ci-cd/github/cocogitto.md:338 | "Renovate et Dependabot rangent sous ce type tout ce qui n'est pas une dépendance de production." | Renovate : `semanticCommitType` par défaut `chore` (`lib/config/options/index.ts:2400-2404`), mais seulement si les semantic commits sont actifs ou détectés. Dependabot : le préfixe vient de la config ou de l'historique, pas d'un défaut `chore` : `pr_name_prefixer.rb:291-297` `if recent_commits_using_chore && !recent_commits_using_build` `"chore"` `else` `"build"`. Un repo sans `chore` récent reçoit `build(deps)`, qui ne bumpe pas avec la config de l'article. Sans préfixe configuré ni historique conventionnel, pas de préfixe du tout. |
| IMPRECISE | docs/ci-cd/github/cocogitto.md:322 | Bloc `text` : `No conventional commits for your repository that required a bump.` | Message réel complet (`standard.rs:19`) : `No conventional commits for your repository that required a bump. Changelogs will be updated on the next bump.` puis `Pre-Hooks and Post-Hooks have been skipped.` Confirmé par run. Le début cité est correct, la citation s'arrête avec un point au milieu d'une phrase. |
| IMPRECISE | docs/ci-cd/github/cocogitto.md:52 | `tar xz --strip-components=1 -C ~/.local/bin ...` | La commande échoue si `~/.local/bin` n'existe pas : `tar: could not chdir to '...'`, rc=1 (testé). L'`install.sh` de l'action fait `mkdir -p "$BIN_DIR"` avant (`install.sh:39`). Ajouter `mkdir -p ~/.local/bin`. L'archive et le chemin `x86_64-unknown-linux-musl/cog` sont corrects (`tar tzf` de la release 7.0.0). |

## Claims vérifiées sans écart

- Types par défaut : seuls `feat` (minor) et `fix` (patch) bumpent, `perf` "Performance Improvements", `chore` "Miscellaneous Chores" sans bump (`settings/mod.rs:617-626`) ; `refactor`, `docs`, `ci` aucun bump (run `cog bump --auto --dry-run` : `No conventional commits ...`, rc=0).
- `perf = { bump_patch = true }` et `chore = { bump_patch = true }` bumpent en patch (v1.2.3 -> v1.2.4), `perf` reste sous "Performance Improvements" ; `chore(docs)` bumpe aussi (scope ignoré).
- `feat!:` et footer `BREAKING CHANGE` : v1.2.3 -> v2.0.0 ; `--patch`/`--minor`/`--major` : v1.2.4, v1.3.0, v2.0.0.
- `cog check --from-latest-tag` sans tag : `Error: unable to get any tag` (`git/error.rs:194`), rc=1.
- Séparateur `- - -` : `Error: cannot find default separator '- - -' in CHANGELOG.md` (`changelog/error.rs:29`) ; insertion juste après le premier `- - -`, format `## [v1.3.0](...) - date`, `#### Features`, `- (**api**) add pagination endpoint - ([abc1234](...)) - auteur` identique au run.
- Sans `tag_prefix`, cog ignore des tags `v1.2.3` (run : `0.1.0` avec un tag `v1.2.3` présent).
- `cog bump` refuse un arbre sale (tracké modifié ou non suivi) : `Error: Untracked files : ... nothing added to commit but untracked files present`.
- `cog verify --file m "fix: x"` : `error: the argument '--file <FILE>' cannot be used with '[MESSAGE]'`, rc=2 ; `cog verify --file m` valide un fichier correct, rejette `bad msg` (rc=1).
- cocogitto-action : v3.11.0 installe 6.3.0 (`install.sh:4`), v4.0.0 installe 6.4.0, v4.2.0 installe 7.0.0 (`version.env`). Le tag flottant `v4` pointe sur 390bda87a19bf627e03ad075c67a11e9ddbb7547 (= v4.0.0, 6.4.0), après `git fetch` du 2026-11-29. Inputs v3 `check` (défaut `'true'`), `check-latest-tag-only`, `release`. En v4 : `command`/`args`/`install-only` ; `Error: No command specified` (`cog.sh:19`).
- Org `cocogitto/cocogitto-action` : remote réel ; commit `cbe452e` `fix(install.sh): s/oknozor/cocogitto/ in remote url`. Redirection de l'ancien nom non testée.
- Pins SHA du workflow : harden-runner v2.22.2, checkout v7.0.1, setup-buildx v4.4.1, login v4.6.0, metadata v6.2.0, build-push v7.4.0, cocogitto-action v4.2.0, goreleaser-action v7.2.3 : tous concordent avec les tags des clones.
- `goreleaser release --release-notes` : `cmd/release.go:62`. Action `version` défaut `'~> v2'`.
- Mécanique awk d'extraction des notes : testée sur le CHANGELOG généré, sort la section de la version.
- Un tag poussé avec `GITHUB_TOKEN` ne déclenche pas d'autre workflow : comportement GitHub documenté, non testé ici (unpinned).

## Fraîcheur

- Releases depuis 2026-10-23 : cocogitto toujours 7.0.0, cocogitto-action toujours v4.2.0 (v4 flottant inchangé). harden-runner v2.23.0, docker/login-action v4.8.0 et goreleaser-action v7.3.0 sont sortis, les pins de l'article sont en retard mais valides (pas une erreur).
- Mots à risque temporel : "À la date du 2026-10-23" (daté, encore vrai au 2026-11-29).

## Tests

- cog 7.0.0 (brew local) dans des repos git jetables sous `scratchpad/work/cocogitto/` : `check --from-latest-tag` sans tag, premier bump `fix` seul vs `feat`, arbre sale, `perf`/`chore` sans et avec `bump_patch`, `chore(docs)`, `feat!`, footer `BREAKING CHANGE`, `refactor`/`docs`/`ci`, CHANGELOG sans séparateur, tags `v*` sans `tag_prefix`, type propre déclaré et non déclaré, `cog verify --file` (simple, invalide, avec message positionnel). Résultats ci-dessus.
- Archive release 7.0.0 téléchargée, `tar tzf` et extraction avec la commande de l'article : OK si le répertoire existe, rc=1 sinon.
- `csv-parse` 5.6.0 et 7.0.3 sous node : l'input `tags` avec commentaire en fin de ligne conserve le commentaire dans la valeur ; `sanitizeTag` simulé par regex.
- Non exécuté : le workflow complet sur GitHub Actions et `docker/metadata-action` buildée (lecture de code seule pour les lignes 250 et 266). Un run docker du binaire a été refusé par le classifieur, remplacé par le `cog` local identique en version.

Tally: claims=42 ERROR=4 OUTDATED=0 IMPRECISE=4
