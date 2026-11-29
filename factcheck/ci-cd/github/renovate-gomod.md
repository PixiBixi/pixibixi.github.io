---
article: docs/ci-cd/github/renovate-gomod.md
checked: '2026-11-29'
commit: 86f6a51e09200791336a576ee7abc86af46ebe48
sources:
- repo: renovate
  path: lib/modules/manager/gomod/artifacts.ts
  lines: 42-111, 281-329
  ref: origin/main
  commit: 5a7b4e78a55cae30eb67a7ff4dc26144aab73770
- repo: renovate
  path: lib/modules/manager/gomod/extract.ts
  lines: 85-135
  ref: origin/main
  commit: 5a7b4e78a55cae30eb67a7ff4dc26144aab73770
- repo: renovate
  path: lib/modules/manager/gomod/readme.md
  lines: 1-120
  ref: origin/main
  commit: 5a7b4e78a55cae30eb67a7ff4dc26144aab73770
- repo: renovate
  path: lib/modules/datasource/go/releases-goproxy.ts
  lines: 515-535
  ref: origin/main
  commit: 5a7b4e78a55cae30eb67a7ff4dc26144aab73770
- repo: renovate
  path: lib/config/options/index.ts
  lines: 3205-3235
  ref: origin/main
  commit: 5a7b4e78a55cae30eb67a7ff4dc26144aab73770
unpinned: 2
---

# docs/ci-cd/github/renovate-gomod.md

Article ajouté le 2026-09-12. Dernier tag renovate lu : 45.4.0.

| Severity | Line | Article | Actual |
|---|---|---|---|
| OUTDATED | docs/ci-cd/github/renovate-gomod.md:114-120 | `version: \`~${parts[0]}.${parts[1]}.x\`` | Depuis le 2026-10-23 (PR #47317, commit 4086667eb, premier tag 44.179.2) la plage est `<=`, pas`~` : `version: \`<=${parts[0]}.${parts[1]}.x\`,`(`lib/modules/manager/gomod/extract.ts:132 @ origin/main`). Message du commit : "We can instead convert it into the range`<=1.26.x`, which allows the same or older minor versions, and continues to filter out newer ones". Le`~` datait de 0e5e38423 (2026-04-29, 43.155.0). |
| OUTDATED | docs/ci-cd/github/renovate-gomod.md:122 | "Avec `go 1.27.1`, la plage vaut `~1.27.x`, donc une release qui demande `go 1.26.0` est rejetée alors qu'elle compile très bien en 1.27. Seules passent les releases qui déclarent notre mineure et celles qui n'ont pas de directive" | Faux depuis 44.179.2 : la plage `<=1.27.x` accepte une release qui déclare `go 1.26.0` et rejette seulement celles qui exigent une mineure plus récente. Le filtre `strict` ne vide donc plus la liste, il fait ce que la doc promet. Le diagnostic du reste de la section (modules sans mise à jour, défaut `none` "le bon") repose sur le comportement 43.155.0 à 44.179.1 et doit être daté ("jusqu'à Renovate 44.179.1") ou réécrit. |
| OUTDATED | docs/ci-cd/github/renovate-gomod.md:124-130 | log `Filtered out 650 non-matching releases out of 652 total for k8s.io/api` et "5 semaines en v0.58.0" | Observation réelle d'une version antérieure à 44.179.2, plus reproductible. À dater (version de Renovate utilisée) sinon le lecteur le rejoue et ne le retrouve pas. |
| ERROR | docs/ci-cd/github/renovate-gomod.md:30 | "`go mod why` le confirme, et sort en code non nul" | Testé en `golang:1.26` : la sortie est bien `(main module does not need module github.com/akamai/AkamaiOPEN-edgegrid-golang/v14)` mais le code de retour vaut 0 (`rc=0`). Un script qui compte sur le code retour pour attraper une majeure morte ne verra rien : il faut tester la sortie (`rg 'does not need'`). |
| IMPRECISE | docs/ci-cd/github/renovate-gomod.md:81 | `> it is known and unavoidable that the majority of major Go upgrades won't be immediately mergeable.` | La citation est celle d'avant le 2026-11-10 (commit e296d254b, Vale). Texte actuel : "Ultimately: it is known and unavoidable that the majority of major Go upgrades will not be immediately mergeable." (`lib/modules/manager/gomod/readme.md @ origin/main`). La doc publiée reprendra ce wording : citation littérale à mettre à jour. |
| IMPRECISE | docs/ci-cd/github/renovate-gomod.md:151 | `> ... Unlike the \`go\` directive, it's valid to keep bumping this ...` | Même commit e296d254b : actuel "Unlike the `go` directive, it is valid to keep bumping this, and you should see updates to it proposed by default." Et "In `go.mod`, the `toolchain` directive essentially means "Use this exact version of go"." est inchangé. |
| IMPRECISE | docs/ci-cd/github/renovate-gomod.md:91 | "Pour les majeures qui, elles, demandent du travail, Renovate recommande de ne pas les laisser arriver toutes seules" | La doc dit seulement : "You might prefer to configure such major updates with `dependencyDashboardApproval=true` so that you can request them on demand, on supported platforms." Suggestion, pas recommandation (et "on supported platforms"). |
| IMPRECISE | docs/ci-cd/github/renovate-gomod.md:153-164 | règle avec `matchDepTypes: ["golang", "toolchain"]` + `matchDepNames: ["go"]` + `rangeStrategy: bump` | Source missing pour la combinaison : la doc ne montre que `golang` + `matchDepNames: ["go"]` + `rangeStrategy: "bump"`. L'ajout de `toolchain` pour grouper dans une même PR n'est pas testé ici (non vérifié, sans dry-run). |

Claims vérifiées sans écart : `mustSkipGoModTidy` (artifacts.ts:298-300, code cité identique), tidy implicite avec `gomodUpdateImportPaths` sur majeure (`isMajorImportPathUpdate`), commande `mod upgrade --mod-name=... -t=<major>` précédée de `go install github.com/marwan-at-work/mod/cmd/mod@latest`, pin par `gomodMod` (doit commencer par `v`, sinon ignoré), saut v0 vers v1 sauf `gopkg.in/`, `gomodTidy` ne couvre que les mises à jour sans majeure sautée, citation "Major upgrades in Go are different ... both the version and module name need to be changed.", `goGenerate` conditionné à `allowedUnsafeExecutions`, `gomodTidyAll`/`gomodMassage`/`gomodVendor`/`gomodSkipVendor`/`gomodTidy1.17`/`gomodTidyE` existent dans `postUpdateOptions`, `gomodTidyAll` déconseillé avec `gomodMassage`, indirects désactivés sauf directives `tool`, Mend app `binarySource=install` lit `go 1.22` comme `^1.22`, `go` directive non bumpée par défaut et `toolchain` oui, datasource go lit la directive `go` de chaque release en mode `strict` (`releases-goproxy.ts:517-530`).

## Tests

- Docker `golang:1.25` puis `golang:1.26` : module important `.../v13/pkg/session`, `go get` de la v14, `go mod why -m .../v14` : message identique à l'article, **exit code 0** (contredit l'article). `go mod tidy` retire bien la ligne v14 (diff go.mod/go.sum, la v14 étant résolue en indirect dans ce test, pas en require direct).
- Lecture du code : `git show origin/main:<path>` après `git fetch` dans `~/Documents/work/src/renovate`, historique via `git log -S`/`git show 4086667eb`, `git tag --contains`.
- Non testé : dry-run Renovate local (`--platform=local`) pour confirmer le comportement `strict` actuel et la règle `golang`+`toolchain` (source lue seulement). Non vérifié : chiffres du log kubectl-klens et "5 semaines en v0.58.0" (observations du dépôt de l'auteur).

Tally: claims=33 ERROR=1 OUTDATED=3 IMPRECISE=4
