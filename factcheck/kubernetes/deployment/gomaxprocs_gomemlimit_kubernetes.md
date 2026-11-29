---
article: docs/kubernetes/deployment/gomaxprocs_gomemlimit_kubernetes.md
checked: '2026-11-29'
commit: 4d8a2cebbf0034e951a611da1e855780bdf1bfc0
sources: []
unpinned: 7
---

# docs/kubernetes/deployment/gomaxprocs_gomemlimit_kubernetes.md

Article daté par le front matter absent, puis par git (article retravaillé pour Go 1.25+). Les clones go et kubernetes étaient vides (blob:none sans fetch), `git fetch` puis `git show origin/<branch>:<path>`. Non sourcé (unpinned) : la phrase "un P99 ou P999 commence à dériver même avec un ratio faible" (ligne 31), c'est de l'opinion d'exploitation, pas un fait vérifiable dans un source.

| Severity | Line | Article | Actual |
|---|---|---|---|
| OUTDATED | docs/kubernetes/deployment/gomaxprocs_gomemlimit_kubernetes.md:84 | "Si l'env var `GOMEMLIMIT` existe, même vide, `automemlimit` ne fait rien et ignore `AUTOMEMLIMIT`" | Depuis automemlimit v1.0.1 (2026-10-21, `@latest` = v1.0.2), seule une `GOMEMLIMIT` non vide bloque `Set`. Avant (v0.7.x) le test était `os.LookupEnv`, donc vrai à l'époque. Test réel avec v1.0.2 : `GOMEMLIMIT=` (vide) puis `go run .` donne `GOMEMLIMIT is updated ... GOMEMLIMIT=120795955`, l'import agit. Donc retirer un `resourceFieldRef` reste nécessaire s'il est rendu non vide, mais une valeur vide ne bloque plus. `memlimit/memlimit.go:98-127 @ origin/main`: `// If GOMEMLIMIT is set to a non-empty value or AUTOMEMLIMIT is set to "off",` et `if val := os.Getenv(envGOMEMLIMIT); val != "" {`. Reformuler : "non vide". |
| IMPRECISE | docs/kubernetes/deployment/gomaxprocs_gomemlimit_kubernetes.md:146 | "Sans `limits.cpu` sur le conteneur, Kubernetes injecte les limits du pod, ou à défaut le CPU allocatable du node" | Vrai seulement avec la feature gate `PodLevelResources` (alpha 1.32, beta et activée par défaut depuis 1.34) et un `spec.resources` posé. Sans cela, c'est directement l'allocatable du node. `pkg/kubelet/kubelet_resources.go:35-37 @ origin/master`: `// If a container has no limits specified, it defaults to the pod-level resources.` / `// If neither container-level nor pod-level resources limits are specified, it defaults` / `// to the node's allocatable resources.` ; `pkg/features/kube_features.go:1998-2001`: `PodLevelResources: {` ... `{Version: version.MustParse("1.34"), Default: true, PreRelease: featuregate.Beta}`. |

## Claims verifiés sans écart (extraits)

- Go 1.25 : GOMAXPROCS = min(CPU logiques/affinity, limite cgroup), arrondi au-dessus, plancher 2, v1 et v2, réévalué au plus 1 fois/s (lignes 35-40). `src/runtime/cgroup_linux.go` : `limit = ceil(limit)` / `limit = max(limit, 2)` / `if int32(limit) < procs`, et `cgroup_linux.go` (internal) lit `cpu.max` (v2) et `cpu.cfs_quota_us` / `cpu.cfs_period_us` (v1). `debug.go:66-67`: `GOMAXPROCS updates are performed up to once per second, or less if the application is idle.`
- Seules les limits du conteneur comptent, limite pod invisible (ligne 44) : `cgroup_linux.go:14-19`: `We only read the limit from the leaf cgroup that actually contains this process.`
- GODEBUG `containermaxprocs` et `updatemaxprocs`, `Changed: 25, Old: "0"`, défaut suit la directive `go` du module principal (ligne 45). Testé : `go 1.24` dans go.mod avec toolchain 1.25 donne `GOMAXPROCS 10` sous `--cpus=1.5`.
- Env var `GOMAXPROCS` > 0 ou `runtime.GOMAXPROCS(n>0)` posent `sched.customGOMAXPROCS`, stoppent les updates ; `GOMAXPROCS(0)` ne fait que lire (ligne 46). `proc.go` et `debug.go:77-84`.
- `GODEBUG=containermaxprocs=0,updatemaxprocs=0` revient à l'ancien comportement (lignes 48-54) : testé, `GOMAXPROCS 10`.
- automaxprocs : arrondi à l'inférieur (`DefaultRoundFunc` = `math.Floor`), min 1, appelle `runtime.GOMAXPROCS`, respecte l'env var `GOMAXPROCS` (lignes 56, 150).
- GOMEMLIMIT illimité par défaut en 1.27, proposal #75164 ouverte (`gh api` : state open, labels Proposal) (ligne 60). Testé : `memlimit 9223372036854775807` sans limite.
- GC CPU limiter 50% (`mgclimit.go:16`: `sets a very conservative limit of 50%`), GC dédié 25% (`gcBackgroundUtilization = 0.25`, soit 8 pour 32) (lignes 62, 197).
- GOMEMLIMIT ne compte pas cgo ni mmap (`garbage.go`: `memory allocated by C code, and memory mapped by syscall.Mmap`), suffixes `MiB` acceptés (lignes 64, 96).
- automemlimit : 90% par défaut, `AUTOMEMLIMIT` ratio ou `off`, `memlimit.Set(memlimit.WithRatio(0.9))` (lignes 68, 82). Testé : `AUTOMEMLIMIT=0.8` donne 107374182. `120795955` = 128Mi x 0.9 confirmé par le run.
- resourceFieldRef : CPU `math.Ceil` avec divisor 1 (`1.5` donne 2, `250m` donne 1), mémoire en bytes, 100% de la limite (lignes 99, 146).
- VPA/HPA (lignes 195-197) : cohérent avec les mises à jour live 1.25 et le ratio 25%.
- Freshness : releases Go 1.26.0 et 1.27.0 (2026-08-19) ne changent rien sur GOMAXPROCS/GOMEMLIMIT dans `doc/next` ; automaxprocs sans release depuis v1.6.0 (2024-07-24).

## Tests

- `docker run --rm --cpus=0.5 -m 128m golang:1.25 go run .` (go.mod `go 1.25`) : `GOMAXPROCS 2`, plancher 2 confirmé.
- Idem `--cpus=1.5` : `GOMAXPROCS 2` ; `GODEBUG=containermaxprocs=0,updatemaxprocs=0` : `GOMAXPROCS 10` (NumCPU).
- go.mod `go 1.24` + toolchain 1.25 : `GOMAXPROCS 10` (ancien comportement).
- automemlimit v1.0.2 sous `-m 128m` : `GOMEMLIMIT=120795955` ; avec `GOMEMLIMIT=` vide : toujours posé (contredit le texte) ; avec `AUTOMEMLIMIT=0.8` : 107374182.
- Non lancé : pod K8s réel (resourceFieldRef lu dans le code Kubernetes, pas exécuté), exemple automaxprocs `maxprocs.Set(maxprocs.Logger(log.Printf))` (API confirmée dans `maxprocs.go:59`).

Tally: claims=38 ERROR=0 OUTDATED=1 IMPRECISE=1
