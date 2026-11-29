---
article: docs/ci-cd/github/renovate-config.md
checked: '2026-11-29'
commit: 2d7cbc1540b08981be645c86af67ff81d720e9b0
sources: []
unpinned: 12
---

# docs/ci-cd/github/renovate-config.md

Article non daté en front matter. Tous les points de comportement ont été relus dans le code de Renovate (clone local, `origin/main` = 45.4.0). Aucun ERROR ni OUTDATED trouvé, 5 IMPRECISE.

| Severity | Line | Article | Actual |
|---|---|---|---|
| IMPRECISE | docs/ci-cd/github/renovate-config.md:139-146 | "La correction tient en une clé" (`forkProcessing: enabled` dans `renovate.json`) | Le test d'init d'un fork ne lit que le fichier de config par défaut, `renovate.json` à la racine. `forkProcessing` placé dans `.github/renovate.json`, `renovate.json5` ou `.renovaterc` n'est pas vu par ce test et le repo reste sauté. `lib/workers/repository/init/apis.ts:63-64` : `const defaultConfigFile = getDefaultConfigFileName(); const repoConfig = await getJsonFile(defaultConfigFile);` puis `lib/config/app-strings.ts:6-7` : `'renovate.json{,c,5}'` en premier, `getDefaultConfigFileName()` renvoie `configFileNames[0]` (`lib/workers/repository/onboarding/common.ts:19-27`). À préciser : "dans `renovate.json` à la racine". |
| IMPRECISE | docs/ci-cd/github/renovate-config.md:133 | "C'est le cas de l'app Mend installée sur « All repositories »" | Source missing : le comportement de l'app hébergée (autodiscover ou non) n'est pas dans le code open source. Le code confirme seulement : `lib/config/options/index.ts:908` "By default, all forked repositories are skipped when in `autodiscover` mode." et `lib/workers/global/config/parse/index.ts:243-245` `if (!config.autodiscover && config.forkProcessing !== 'disabled') { ... config.forkProcessing = 'enabled'; }`. |
| IMPRECISE | docs/ci-cd/github/renovate-config.md:34 | "laisse npx utiliser la version qu'il a en cache. Le cache local datait de plusieurs majeures" | Source missing : anecdote d'environnement, non reproduite (le test npx n'a pas pu être lancé, voir Tests). La recommandation d'épingler reste correcte. |
| IMPRECISE | docs/ci-cd/github/renovate-config.md:118-127 | "Une version plus ancienne refusait" + message `packageRules: You have included an unsupported manager...` | Non daté : le contrôle a été retiré par la PR #37073 (commit 81e6f0250, 2025-07-20), première version contenant le retrait : 41.40.0. Il disparaît car `matchManagers` accepte désormais les `regexOrGlob`, donc toute chaîne est un motif valide. Le préfixe réel du message est `currentPath`, donc `packageRules[0]:` et pas `packageRules:` (`41.39.0:lib/config/validation-helpers/managers.ts` : `` `${currentPath}:\n You have included an unsupported manager in a package rule. Your list: ${String(resolvedRule.matchManagers)}.\n Supported managers are: (${allManagersList.join(', ')}).` ``). Citation du message reconstruite, non rejouée. |
| IMPRECISE | docs/ci-cd/github/renovate-config.md:20, 69, 179 | `renovate@44.39.2`, "Testé avec Renovate 44" | Dernière version au 2026-11-29 : 45.4.0 (`git tag --sort=-creatordate`, hook `additional_dependencies: [renovate@45.4.0]`). Le comportement décrit est inchangé en 45 (lu dans `lib/config-validator.ts` et `lib/config/validation.ts` @ 5a7b4e78). Le 44.39.2 existe bien (tag et `.pre-commit-hooks.yaml @ 44.39.2` : `additional_dependencies: [renovate@44.39.2]`). Rien à corriger sauf à dater l'exemple. |

## Claims confirmées (tentative de réfutation sans contre-exemple)

- `--no-global` ajouté en janvier 2026 : commit 9a4ae7ae3 (#40547), 2026-01-21, premier tag 42.88.0. Help : "When specifying [config-files], Renovate will treat them as global self-hosted configuration files. You can disable this behaviour with --no-global".
- Sortie `Validating X as global config` / `as repo config` seulement quand un fichier est passé ; sans argument `Validating renovate.json` : `lib/config-validator.ts` (`logger.info(\`Validating ${file} as ${configType} config\`)` côté `files.length`,`logger.info(\`Validating ${file}\`)` sinon). `Config validated successfully against N file(s)` confirmé.
- Option globale rejetée en mode repo, acceptée en global : `lib/config/validation.ts:343` "The \"${key}\" option is a global option reserved only for Renovate's global configuration and cannot be configured within a repository's config file." (émise comme warning, le validateur sort quand même en 1). `autodiscover` est `globalOnly: true` ; `binarySource` aussi. Clé inconnue refusée dans les 2 modes : `lib/config/validation.ts:422` `Invalid configuration option`. Seule différence cosmétique : l'article cite le message sans le point final.
- `--strict` : migration nécessaire fait échouer (`if (strict && !isMigrationApplied) { returnVal = 1; }`), sans `--strict` seul un warn. Le reste du comportement ("case à cocher du dashboard") non vérifié ligne à ligne mais plausible.
- Hook : `minimum_pre_commit_version: 3.6.0`, `language: node`, `additional_dependencies: [renovate@<rev>]`, `files: '(^|/).?renovate(?:rc)?(?:\.json[c5]?)?$'` (couvre `renovate.json`, `.renovaterc`, `renovate.json5`, `.github/renovate.json`). Le `rev` du hook égale la version de Renovate (tags 44.39.2, 45.4.0 des deux dépôts alignés).
- Manager `pre-commit` : `enabled: false` dans `defaultConfig` (`lib/modules/manager/pre-commit/index.ts:14`), preset `:enablePreCommit` = `'pre-commit': { enabled: true }` (`default.preset.ts:229-234`), équivalent à `{"pre-commit": {"enabled": true}}`. Note de PR : `prBodyNotes` "Note: The `pre-commit` manager in Renovate is not supported by the `pre-commit` maintainers or community. Please do not report any problems there..." (sauf `RENOVATE_X_SUPPRESS_PRE_COMMIT_WARNING`).
- `"// clé"` refusé : même chemin `Invalid configuration option`. Issue `Action Required: Fix Renovate Configuration` et "Renovate will stop PRs until it is resolved" : `lib/workers/repository/error-config.ts:14-16`. `description` valide (`scopes: ['any']`, type array de strings avec `allowString: true`) à la racine et dans une packageRule.
- `github-runners` est une datasource (`static readonly id = 'github-runners'`), les labels sont extraits par le manager `github-actions` (`extract.ts:237-255`, `depType: 'github-runner'`, `datasource: GithubRunnersDatasource.id`), donc `matchManagers: ["github-actions"]` les couvre. `ubuntu-24.04` et `macos-26` existent dans la datasource.
- `forkProcessing` : défaut `auto`, valeurs `auto|enabled|disabled`, sauté en autodiscover ; hors autodiscover forcé à `enabled` (`parse/index.ts:243-245`). Fork non traité : `REPOSITORY_FORKED`, donc ni onboarding, ni dashboard, ni issue de config.
- `gh api repos/OWNER/REPO --jq '{fork: .fork, parent: .parent.full_name}'` : champs `fork` et `parent.full_name` standard de l'API REST repo (non rejoué, pas d'appel réseau).
- Forks GitHub créés avec issues désactivées : comportement documenté GitHub (non sourcé dans le clone, plausible, le dashboard Renovate exige les issues).
- `actions/checkout` `3d3c42e5aac5ba805825da76410c181273ba90b1` = `v7.0.1` (clone local `~/Documents/work/src/checkout`).

## Tests

- Tentative d'exécution des snippets dans `docker run --rm node:22` (npx renovate-config-validator sur 4 configs, versions 44.39.2 et 45.4.0, modes global et `--no-global --strict`) : refusée par le classifieur de permissions de la session. Non contourné. Les sorties de l'article (lignes 49-56 et 118-125) ne sont donc pas rejouées, seulement relues dans le code.
- `git fetch` puis lecture via `git show origin/main:<path>` de renovate, pre-commit-hooks et checkout : OK.
- `git tag --contains 9a4ae7ae3` : 42.88.0. `git tag --contains 81e6f0250` : 41.40.0. `git tag | rg ^44.39.2$` : présent.
- Les blocs yaml/json ne sont pas revérifiés (hook `check-code-blocks`).

Tally: claims=30 ERROR=0 OUTDATED=0 IMPRECISE=5
