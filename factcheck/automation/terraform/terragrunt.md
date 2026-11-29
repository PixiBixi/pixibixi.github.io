---
article: docs/automation/terraform/terragrunt.md
checked: '2026-11-29'
commit: f192b893304f5cfe2be5ecd231a60ee0cb53ce83
sources:
- repo: terragrunt
  path: internal/worktrees/worktrees.go
  lines: 355-398
  ref: origin/main
  commit: 222eb7a464814623a6a6433b492331fa699a5645
- repo: terragrunt
  path: internal/cli/flags/shared/filter.go
  lines: 60-100
  ref: origin/main
  commit: 222eb7a464814623a6a6433b492331fa699a5645
- repo: terragrunt
  path: internal/queue/queue.go
  lines: 440-460
  ref: origin/main
  commit: 222eb7a464814623a6a6433b492331fa699a5645
- repo: terragrunt
  path: pkg/config/dependency.go
  lines: 1110-1135, 1627-1633
  ref: origin/main
  commit: 222eb7a464814623a6a6433b492331fa699a5645
- repo: terragrunt
  path: pkg/options/options.go
  lines: 43-44
  ref: origin/main
  commit: 222eb7a464814623a6a6433b492331fa699a5645
- repo: terragrunt
  path: docs/src/data/changelog/v1.2.0/read-dependency-outputs-from-state.mdx
  lines: 1-14
  ref: origin/main
  commit: 222eb7a464814623a6a6433b492331fa699a5645
- repo: terragrunt
  path: docs/src/content/docs/04-reference/01-hcl/02-blocks.mdx
  lines: 1337-1339
  ref: v1.1.6
  commit: be24121b42597ca0ba9b311e76961927b91a5b30
- repo: terragrunt
  path: docs/src/content/docs/07-process/01-1-0-guarantees.mdx
  lines: 115-117
  ref: origin/main
  commit: 222eb7a464814623a6a6433b492331fa699a5645
unpinned: 5
---

# docs/automation/terraform/terragrunt.md

Article non daté en front matter, écrit pour Terragrunt 1.x. Binaire testé : 1.1.6 (installé localement). Dernière version upstream lue : v1.2.3 (2026-11-25).

| Severity | Line | Article | Actual |
|---|---|---|---|
| ERROR | docs/automation/terraform/terragrunt.md:13 | "Les anciennes formes sont **dépréciées, pas supprimées** : elles marchent encore avec un warning ... Un tutoriel qui parle de `run-all` date d'avant, mais son code tourne toujours." | Faux sur 1.1.6 : `run-all`, `render-json`, `hclfmt`, `graph-dependencies`, `plan-all` échouent tous. Run réel : `terragrunt run-all plan` donne `ERROR unknown command: "run-all". Terragrunt no longer forwards unknown commands by default. Use 'terragrunt run -- run-all ...' or a supported shortcut.` Même erreur pour `render-json`. Le code de `origin/main` n'enregistre plus ces commandes (aucun `"run-all"` dans `internal/cli`, seul `aws-provider-patch` utilise encore `controls.NewDeprecatedCommand`, `internal/cli/commands/aws-provider-patch/cli.go:72`). La doc `docs/src/data/strict-controls/cli-redesign.mdx` @ origin/main liste encore `run-all` et `render-json` comme "deprecated" avec un warning (`The \`run-all plan\` command is deprecated and will be removed in a future version`), elle est en retard sur le code : le code gagne. Un lecteur qui copie un tutoriel`run-all` se prend une erreur, pas un warning. |
| IMPRECISE | docs/automation/terraform/terragrunt.md:13 | "la politique annoncée est de les garder au moins jusqu'à la 2.0" | La promesse explicite "until at least Terragrunt 2.0" ne vise que le pattern du `terragrunt.hcl` racine : `docs/src/content/docs/08-migrate/01-migrating-from-root-terragrunt-hcl.md` @ origin/main : "Terragrunt will not remove support for the old pattern until at least Terragrunt 2.0". La politique générale est l'inverse : `docs/src/content/docs/07-process/01-1-0-guarantees.mdx` @ origin/main : "If functionality is deprecated in 1.x, it will likely be removed in 2.x." Pour `run-all` aucune promesse de ce type (et la commande n'existe déjà plus, voir ligne ci-dessus). |
| ERROR | docs/automation/terraform/terragrunt.md:189 | "`--filter-affected` ... ne matche que les units dont le `terragrunt.hcl` a été modifié, ajouté ou supprimé" | Tout fichier modifié à côté d'un `terragrunt.hcl` sélectionne l'unit, et un fichier lu par d'autres units les sélectionne aussi (filtre `reading`). Testé sur 1.1.6 : commit qui ne touche que `live/vpc/main.tf`, `terragrunt find --filter-affected` renvoie `live/vpc`. Source : `internal/worktrees/worktrees.go:355-398` @ origin/main, `default:` du switch : `// A changed file beside a unit means that unit was modified.` puis `if hasUnitConfigBeside(toTree, diffPath)`, sinon `// Otherwise, we'll consider it a file that could potentially be read by other units, and needs to be tracked using a reading filter.`. La doc `03-features/08-filter/06-git.mdx` ne mentionne que `terragrunt.hcl`, elle est incomplète. Conséquence pour le lecteur : il croit qu'un changement de `main.tf` local à une unit ne sera pas planifié par la CI, c'est le contraire. Le reste de la phrase est exact : les dépendantes ne sont pas incluses (testé : changement dans `vpc`, `find --filter-affected` ne renvoie pas `gke` qui en dépend, `find --filter '...[main...HEAD]'` renvoie `live/gke` et `live/vpc`). |
| OUTDATED | docs/automation/terraform/terragrunt.md:150 | "`dependency` est le mauvais outil : il va faire tourner un `terraform output` pour rien à chaque parse" | Depuis v1.2.0 (2026-10-21) les outputs sont lus directement dans le state pour S3, GCS et Azure, sans `terraform output`. `docs/src/data/changelog/v1.2.0/read-dependency-outputs-from-state.mdx` @ origin/main : "Terragrunt reads dependency outputs straight from the remote state object, without initializing each dependency to run `tofu output` or `terraform output` against it. This covers the S3, GCS, and Azure Storage (`azurerm`) backends." Avant 1.2.0 (testé sur 1.1.6, backend local) c'est bien `Running command: terraform output -json`. Le conseil `dependencies` ou `skip_outputs = true` reste valide pour ordonner sans lire (testé : `skip_outputs = true` garde l'arête DAG, `terragrunt dag graph` affiche `"live/dns" -> "live/apis"`), seule la justification "terraform output pour rien" est périmée sur GCS. Les backends sans lecteur direct (local par exemple) et le fallback gardent `terraform output -json`. |
| IMPRECISE | docs/automation/terraform/terragrunt.md:134 | "la doc est explicite : *any existing state will be used as is. If the dependency does not have an existing state (it hasn't been applied yet), then the mocks will be used*" | Citation verbatim de la doc jusqu'à v1.1.6 (`docs/src/content/docs/04-reference/01-hcl/02-blocks.mdx:1337-1339` @ v1.1.6 : "`no_merge` (default) - any existing state will be used as is. If the dependency does not have an existing state (it ..."), mais plus présente sur `origin/main` : la doc a été réécrite (`docs/src/data/hcl/blocks/dependency.mdx` : "`no_merge` uses the dependency's outputs as they are, and uses `mock_outputs` only when it has none."). Comportement confirmé par test : unit appliquée, output renommé, `terragrunt plan` sur la dépendante donne `This object does not have an attribute named "network_name".` en `no_merge`, et `n = "mock-network"` avec `shallow`. Nuance : "une unit déjà appliquée n'utilise donc aucun mock" est vrai pour `plan`/`apply`, pas pour `render`/`render-json`, qui retombent sur les mocks quelle que soit la liste `mock_outputs_allowed_terraform_commands` (`pkg/config/dependency.go:1132` `return defaultOutputsSet && allowedCommand \|\| isRenderJSONCommand(pctx) \|\| isRenderCommand(pctx)`, et `:1632` `return isRemoteStateMissing(err) \|\| isRenderJSONCommand(pctx) \|\| isRenderCommand(pctx)`). |
| IMPRECISE | docs/automation/terraform/terragrunt.md:218 | "`terragrunt render` ... montre le résultat après héritage du `root.hcl` et évaluation des `locals`" | Vrai, mais avec une dépendance non appliquée ou illisible, `render` affiche les `mock_outputs` sans condition de commande (voir ligne précédente) : la valeur vue n'est pas forcément la valeur réelle. Testé : `terragrunt render --format json` sur une unit à dépendance en erreur affiche `"network":""` et le mock déclaré dans le bloc `dependency`. Source de la doc : `docs/src/data/flags/dependency-fetch-output-from-state.mdx` @ origin/main : "The render commands retain their tolerant behavior and can use configured mocks regardless of the command allow-list." |
| IMPRECISE | docs/automation/terraform/terragrunt.md:209 | "# Les units découvertes, groupées par étage du DAG" `terragrunt find --dag` | `--dag` trie par ordre de dépendances, pas de groupement visible. Testé sur 1.1.6 : `find` donne `live/apis, live/dns, live/gke, live/vpc` (ordre lexical), `find --dag` donne `live/apis, live/vpc, live/dns, live/gke` (liste plate, dépendances d'abord). `docs/src/data/commands/find.mdx` @ origin/main : "When using DAG mode, configurations with no dependencies appear first, followed by configurations that depend on them". |
| IMPRECISE | docs/automation/terraform/terragrunt.md:171 | "un `run --all plan` complet en CI coûte des dizaines de minutes" | Source missing : chiffre non sourcé, dépend du repo. |
| IMPRECISE | docs/automation/terraform/terragrunt.md:261 | "Sur un monorepo, ça se compte en dizaines de Go" | Source missing : chiffre non sourcé. |
| IMPRECISE | docs/automation/terraform/terragrunt.md:193 | "d'où les `429` sur les API GCP" | Source missing : le "pas de plafond par défaut" est confirmé (`pkg/options/options.go:43-44` @ origin/main : `// DefaultParallelism sets no limit on parallelism.` `DefaultParallelism = math.MaxInt32`), le lien causal avec les 429 GCP n'est pas sourcé. |

## Claims vérifiées sans écart

- Un dossier = une unit = un state ; `remote_state` avec `generate`/`if_exists = "overwrite_terragrunt"` et `prefix = path_relative_to_include()` (backend local testé en remplacement de `gcs`, chemin du state = chemin de l'unit).
- `env.hcl` et `region.hcl` sans `terragrunt.hcl` ne sont pas découverts comme units (`terragrunt find` ne les liste pas).
- `//gke-cluster` : avec `//` l'init réussit (`Terraform has been successfully initialized`), sans `//` l'erreur est `fatal: '.../modules.git/gke-cluster' does not appear to be a git repository` et ne mentionne pas le `//`.
- `dependency` pose une arête DAG (`dag graph`), `dependencies { paths }` et `skip_outputs = true` aussi.
- `mock_outputs_allowed_terraform_commands` : défaut = toutes les commandes si non défini (`dependency.go:1114-1130`), l'article le met bien en liste explicite.
- `mock_outputs_merge_strategy_with_state` défaut `no_merge` (`docs/src/data/hcl/blocks/dependency.mdx` : `default: '"no_merge"'`), `shallow` fabrique le plan vert avec mock (testé).
- Syntaxe filter : `**` cité verbatim (`03-features/08-filter/03-path.mdx` : "globs used in path-based expressions will not recursively match nested directories unless you use the `**` wildcard"), `...` après = dépendances, avant = dépendants (`05-graph.mdx` : "Use `...` *before* a target expression to include the target and all components that depend on it").
- `--filter-affected` = `[<branche par défaut>...HEAD]` (`internal/cli/flags/shared/filter.go`, `gitRunner.GetDefaultBranch`).
- `--parallelism` sans plafond par défaut, `--fail-fast` saute toutes les entrées non démarrées (`internal/queue/queue.go:448` : `if q.FailFast { for _, n := range q.Entries { if isTerminalOrRunning(n.Status) { continue } n.Status = StatusEarlyExit } ... return }`).
- `run --all` ajoute `-auto-approve` (aide : `--no-auto-approve  Don't automatically append '-auto-approve' ... run with 'run --all'`), `terragrunt apply` seul ne le fait pas (testé : `error asking for approval: EOF`).
- `--queue-ignore-dag-order`, `--destroy-dependencies-check` (off par défaut, `run.go:32` `opts.CheckDependentUnits = opts.DestroyDependenciesCheck`), `--provider-cache`, `--non-interactive`, `--no-color` existent.
- `terragrunt dag graph` sort du DOT ; `render --json -w`, `--format json` existent.
- `find_in_parent_folders()` sans argument sur un `terragrunt.hcl` racine : `WARN Using terragrunt.hcl as the root of Terragrunt configurations is an anti-pattern, and no longer recommended. In a future version of Terragrunt, this will result in an error.` (déprécié, confirmé).
- Stacks : `terragrunt stack generate` crée `.terragrunt-stack/`, `stack run -- plan`, `stack output`, `stack clean` (supprime `.terragrunt-stack`), `values.cluster_name` lu côté unit (tous testés).
- `inputs` passés en `TF_VAR_*` (`internal/runner/runcfg/types.go:26`), un input non déclaré dans le module ne produit aucun warning (testé avec `typo_input`, log debug sans warning).
- Freshness : v1.1.6 (2026-09-21) vers v1.2.3 (2026-11-25), seul changement touchant une claim : lecture des outputs depuis le state par défaut en v1.2.0 (ligne 150). Pas de mot time-bound ("bientôt", "preview") dans l'article.

## Tests

- Binaire local `terragrunt 1.1.6` + `terraform` (pas de tofu), `TG_TF_PATH=terraform`, fixtures dans `/private/tmp/claude-503/-Users-jeremy-Documents-perso-git-pixibixi-github-io/e8c9ab85-17fa-4b17-b560-c53b7b061d6d/scratchpad/work/terragrunt/` (pas de docker, tout tourne en local avec backend `local`).
- `terragrunt run-all validate` / `run-all plan` / `render-json` / `hclfmt` / `graph-dependencies` / `plan-all` : ERROR `unknown command`, aucun warning de dépréciation.
- `find --dag`, `dag graph`, `find`, `find --filter-affected`, `find --filter '[main...HEAD]'`, `find --filter '...[main...HEAD]'`, `find --filter './live/**'` : résultats cités ci-dessus. `run --all --filter-affected -- plan` sur un commit touchant seulement `main.tf` : planifie `live/vpc` seul.
- Mocks : vpc appliquée, output renommé : `no_merge` donne `Unsupported attribute`, `shallow` donne `n = "mock-network"`.
- `skip_outputs = true` : arête DAG conservée dans `dag graph`. `dependency` classique sur backend local : `Running command: terraform output -json`.
- `terragrunt apply` (unit seule) sans `-auto-approve` : `error asking for approval: EOF`.
- Source `git::file://.../modules.git//gke-cluster?ref=v1.4.0` (init OK) vs sans `//` (`does not appear to be a git repository`).
- Stack `terragrunt.stack.hcl` (2 units) : `stack generate`, `stack run -- plan`, `stack output`, `stack clean` OK.
- `find_in_parent_folders()` sur un `terragrunt.hcl` racine : WARN anti-pattern ; avec `TG_STRICT_CONTROL=root-terragrunt-hcl` : ERROR.
- Non testé : backend `gcs` réel (pas de GCP), 429 GCP, `--provider-cache` en charge, taille du `.terragrunt-cache`, comportement v1.2.x des commandes (binaire 1.1.6 seulement, v1.2.x lu dans le source).
- Les blocs `hcl` du `root.hcl` n'ont pas été exécutés tels quels (backend `gcs`) : variante `local` identique côté `generate` et `path_relative_to_include()`.

Tally: claims=46 ERROR=2 OUTDATED=1 IMPRECISE=7
