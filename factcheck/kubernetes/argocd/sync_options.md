---
article: docs/kubernetes/argocd/sync_options.md
checked: '2026-11-29'
commit: 48d6b17b68548924f488cc9ea55555600f3ab465
sources:
- repo: argo-cd
  path: docs/user-guide/sync-options.md
  lines: 1-591
  ref: origin/master (v3.6.3 le plus récent)
  commit: 9577506733b2040e071abad3f27263f193acfa19
- repo: argo-cd
  path: gitops-engine/pkg/sync/sync_context.go
  lines: 337-355, 465-490, 1136-1200, 1325-1340, 1440-1545, 1650-1720
  ref: origin/master
  commit: 9577506733b2040e071abad3f27263f193acfa19
- repo: argo-cd
  path: gitops-engine/pkg/utils/kube/resource_ops.go
  lines: 322-336, 438-500, 578-635
  ref: origin/master
  commit: 9577506733b2040e071abad3f27263f193acfa19
- repo: argo-cd
  path: controller/sync.go
  lines: 205-300, 380-420
  ref: origin/master
  commit: 9577506733b2040e071abad3f27263f193acfa19
- repo: argo-cd
  path: controller/appcontroller.go
  lines: 1330-1340, 1425-1470
  ref: origin/master
  commit: 9577506733b2040e071abad3f27263f193acfa19
- repo: argo-cd
  path: cmd/argocd/commands/app.go
  lines: 3336-3380
  ref: origin/master
  commit: 9577506733b2040e071abad3f27263f193acfa19
- repo: argo-cd
  path: pkg/apis/application/v1alpha1/types.go
  lines: 4655-4680
  ref: origin/master
  commit: 9577506733b2040e071abad3f27263f193acfa19
- repo: kubernetes
  path: staging/src/k8s.io/kubectl/pkg/cmd/apply/patcher.go
  lines: 270-294
  ref: origin/master
  commit: ce9710e510979a14cdbe27f70fd695cf5a703db7
unpinned: 0
---

# docs/kubernetes/argocd/sync_options.md

Note : `git fetch` a échoué dans le sandbox pour argo-cd, les SHA lus sont ceux du dernier fetch local (HEAD du 2026-11-29 12:07, tag le plus récent `v3.6.3`). Kubernetes a bien été fetch.

| Severity | Line | Article | Actual |
|---|---|---|---|
| ERROR | docs/kubernetes/argocd/sync_options.md:95 | "Replace ... Utile pour les ressources qui refusent les patches ou quand un champ immuable a changé." | `Replace=true` seul ne règle pas un champ immuable : `kubectl replace` fait un PUT que l'API server rejette. Il faut `Force=true` en plus (replace `--force` = delete puis create). Testé sur kind v1.37.0 : `kubectl replace -f job2.yaml` répond `* spec.template: Invalid value: ...: field is immutable`, alors que `kubectl replace --force` répond `job.batch "j1" deleted from default namespace` puis `job.batch/j1 replaced`. Dans les sources, la doc ArgoCD ne cite que le cas de la ressource trop grosse pour l'annotation : `docs/user-guide/sync-options.md` "a resource spec might be too large and won't fit into the `kubectl.kubernetes.io/last-applied-configuration` annotation". |
| OUTDATED | docs/kubernetes/argocd/sync_options.md:114 | "Avec `ServerSideApply=true` et sans `Replace`, il est ignoré." | Vrai depuis ArgoCD v3.6.0 seulement (fix du 2026-09-11, commit ba8600cb7 "fix(sync): do not pass --force to server-side apply (#29624)"). Avant, `Force=true` + SSA passait `--force` à `kubectl apply --server-side`, que kubectl rejette : testé, `error: --force cannot be used with --server-side`. Source : `gitops-engine/pkg/utils/kube/resource_ops.go:493-495 @ origin/master` "kubectl rejects --force together with --server-side; conflicts are already forced via --force-conflicts, so the force flag has no meaning under SSA." |
| IMPRECISE | docs/kubernetes/argocd/sync_options.md:114 | "`kubectl apply --force`, qui ne supprime et recrée que si l'apply échoue, sur un champ immuable par exemple" | Pas n'importe quel échec : uniquement un `Conflict` ou un `Invalid`. `staging/src/k8s.io/kubectl/pkg/cmd/apply/patcher.go:287 @ origin/master` : `if (apierrors.IsConflict(err) \|\| apierrors.IsInvalid(err)) && p.Force {` puis `deleteAndCreate`. Testé : `kubectl apply --force` sur un Job au `spec.template` modifié passe en `configured` (alors que sans `--force` : `field is immutable`). Aussi, avec `Replace=true,Force=true`, les CRDs et Namespaces existants ne sont jamais supprimés/recréés (`sync_context.go:1472` : update au lieu de replace), ce que la phrase "supprime et recrée la ressource à chaque sync" ne dit pas. |
| IMPRECISE | docs/kubernetes/argocd/sync_options.md:14 | "Elles se posent à 2 endroits : dans `syncPolicy.syncOptions` de l'Application ou en annotation sur une ressource spécifique." | Plusieurs options n'existent qu'au niveau de l'Application : `CreateNamespace`, `ApplyOutOfSyncOnly`, `PrunePropagationPolicy`, `RespectIgnoreDifferences`, `FailOnSharedResource`, `ClientSideApplyMigration` ne sont lues que depuis `syncOp.SyncOptions` (`controller/sync.go:220, 283-289, 302, 392-403 @ origin/master`, ex. `sync.WithResourceModificationChecker(syncOp.SyncOptions.HasOption("ApplyOutOfSyncOnly=true"), ...)`). Seules `Prune`, `Delete`, `Replace`, `Force`, `ServerSideApply`, `PruneLast`, `Validate`, `SkipDryRunOnMissingResource` ont aussi la forme annotation (`sync_context.go` via `HasAnnotationOption`), `Force` seulement en annotation. |
| IMPRECISE | docs/kubernetes/argocd/sync_options.md:156 | `Prune=confirm` / `Delete=confirm` (l. 156-197) et `ClientSideApplyMigration` (l. 89) donnés sans version | `Prune=confirm` et `Delete=confirm` sont arrivés avec ArgoCD v2.14.0, `ClientSideApplyMigration` avec v3.1.0 (`git log -S` sur `docs/user-guide/sync-options.md`, puis `git tag --contains` : commits 7c9bd2d2d et dc1d148a5). Une instance plus ancienne ignore ces options sans erreur. |

## Revendications vérifiées sans écart (42 au total)

- l. 36-39 plusieurs options séparées par une virgule dans une annotation : doc `sync-options.md` ligne 3 "can be concatenated".
- l. 46 ArgoCD ne crée pas les namespaces par défaut : doc "the Application will fail to sync if the namespace doesn't exist". `managedNamespaceMetadata` (l. 53-63) : doc OK.
- l. 69-71 client-side apply par défaut, limite de l'annotation `last-applied-configuration` : testé, `The ConfigMap "big2" is invalid: metadata.annotations: Too long: may not be more than 262144 bytes` en client-side, `serverside-applied` en SSA. 262144 octets = 256 KiB, "256 KB" acceptable.
- l. 78 `kubectl apply --server-side --force-conflicts` : doc "Argo CD will use the `kubectl apply --server-side --force-conflicts` command" et `resource_ops.go:496 o.ForceConflicts = serverSideApply`.
- l. 80-86 `ServerSideApply=false` en annotation désactive SSA : `sync_context.go:1332` `SyncOptionDisableServerSideApply`.
- l. 89 migration CSA : défaut activé (`sync_context.go:288 enableClientSideApplyMigration: true`), manager par défaut `kubectl-client-side-apply` (`common/types.go:60`), désactivation `ClientSideApplyMigration=false` (`controller/sync.go:403`), annotation `argocd.argoproj.io/client-side-apply-migration-manager` lue sur l'Application (`controller/sync.go:293`).
- l. 106 CRDs et Namespaces : update au lieu de replace (`sync_context.go:1469-1472`, uniquement quand la ressource existe déjà, sinon create).
- l. 108 `Replace` prioritaire sur SSA : doc "`Replace=true` takes precedence over `ServerSideApply=true`", code `sync_context.go:1467` (la branche replace passe avant apply).
- l. 114-120 `Replace=true,Force=true` : `ReplaceResource(..., force)` puis `ForceDeletion = force` (`resource_ops.go:632`), vérifié par le test `kubectl replace --force`.
- l. 129 prune avant apply dans chaque wave, `PruneLast` en dernière wave : `sync_context.go:1682-1715` ("// prune first", retour si l'état n'est pas `successful`), `1169-1186` (`syncPhaseLastWave + 1`).
- l. 136-137 Deployment vers StatefulSet sans `PruneLast` : conséquence directe du "prune first" ci-dessus.
- l. 145-146 `Prune=false` : app reste `OutOfSync` (doc "The app will be out of sync if Argo CD expects a resource to be pruned"), `sync_context.go:1519` `ignored (no prune)`.
- l. 158-174 `Prune=confirm` : pending avant tout prune et toute création (`sync_context.go:1684-1690`), `Syncing` (doc), option au niveau Application avec priorité à l'annotation (`objRequiresPruneConfirmation`, l. 337-346), CLI `confirm-deletion` pose `argocd.argoproj.io/deletion-approved` sur l'Application avec `metav1.Now().Format(time.RFC3339)` (`cmd/argocd/commands/app.go:3368`), comparaison avec `state.StartedAt` (`controller/sync.go:406`, `types.go:4668-4680`, un horodatage égal ou postérieur confirme).
- l. 180-197 `Delete=false`/`Delete=confirm` : `appcontroller.go:1334-1336` (annotation puis option Application), confirmation `deletion-approved` (`appcontroller.go:1432`), doc "Application remains in a Deleting state until approval".
- l. 203-210 `ApplyOutOfSyncOnly` : doc (thousands of objects, `status.operationState.syncResult.resources`, "Sync Hooks will still run").
- l. 216-225 `SkipDryRunOnMissingResource` : doc (même sync = skip automatique, Gatekeeper, `the server could not find the requested resource`, "The dry run will still be executed if the CRD is already present"), annotation et option Application (`sync_context.go:1114`, `controller/sync.go:418`).
- l. 231-248 `RespectIgnoreDifferences` : doc ("applied as-is", "pre-patching the desired state", "only effective when the resource is already created").
- l. 254-265 `PrunePropagationPolicy` : foreground par défaut (`sync_context.go:1532`, `controller/sync.go:281`), trois valeurs (`controller/sync.go:283-288`).
- l. 271-279 `FailOnSharedResource` : `controller/sync.go:220`, désactivé par défaut.
- l. 285-286 `Validate=false` : doc `--validate=false`, `RawExtension`, ServiceCatalog.

## Tests

- `kind create cluster` (kindest/node v1.37.0, kubectl v1.37.1) puis, sur un Job : `kubectl apply` avec `spec.template` modifié : `field is immutable`. `kubectl apply --force` : `job.batch/j1 configured` (delete/create interne). `kubectl replace` : `field is immutable` (spec.selector et spec.template). `kubectl replace --force` : `deleted` puis `replaced`. `kubectl apply --server-side --force` : `error: --force cannot be used with --server-side`.
- ConfigMap de 200 kB puis 500 kB : client-side apply passe puis échoue en `metadata.annotations: Too long: may not be more than 262144 bytes`, SSA passe dans les 2 cas.
- Les blocs `yaml` ne sont pas revérifiés (hook `check-code-blocks`). Pas d'instance ArgoCD lancée : les comportements du controller sont lus dans le code et la doc.
- Fraîcheur : releases jusqu'à `v3.6.3`. Non contradictoire mais absent de l'article : `SkipHealthCheck=true` (commit 5f6569ec5, 2026-10-20), et depuis 3.6 un Application en `ServerSideApply=true` utilise le server-side diff (`docs/operator-manual/upgrading/3.5-3.6.md`, "Applications that enable the `ServerSideApply=true` sync option now calculate diffs using Server-Side Diff").
- Nettoyage : cluster `fc-sync` supprimé (deuxième `kind delete cluster` OK).

Tally: claims=42 ERROR=1 OUTDATED=1 IMPRECISE=3
