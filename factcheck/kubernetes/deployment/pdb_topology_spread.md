---
article: docs/kubernetes/deployment/pdb_topology_spread.md
checked: '2026-11-29'
commit: 1b218fcc2183f2f0fc4233d8c4be287e060a93f1
sources:
- repo: kubernetes
  path: pkg/controller/disruption/disruption.go
  lines: 856-900, 1010-1040
  ref: origin/master
  commit: ce9710e510979a14cdbe27f70fd695cf5a703db7
- repo: kubernetes
  path: staging/src/k8s.io/api/core/v1/types.go
  lines: 5206-5223
  ref: origin/master
  commit: ce9710e510979a14cdbe27f70fd695cf5a703db7
unpinned: 8
---

# docs/kubernetes/deployment/pdb_topology_spread.md

Article datee du 2026-09-05 (premier commit), dernier commit 2026-10-22. Kubernetes courant : v1.37.x. Les 2 sources non epinglees sont des pages de doc GKE (WebFetch de docs.cloud.google.com : node-pool-upgrade-strategies, cluster-autoscaler, how-to/node-pool-upgrade-strategies, how-to/upgrading-a-cluster), confirmant 1h de respect des PDB en surge, soak d'1h par defaut en blue-green, "Unlike eviction, deletion doesn't respect PDBs and forcibly deletes the Pods.", "The cluster autoscaler does not support strict Pod topology spread constraints" avec `DoNotSchedule`, flags gcloud, "You cannot roll back node pools once they have been successfully upgraded."

| Severity | Line | Article | Actual |
|---|---|---|---|
| IMPRECISE | docs/kubernetes/deployment/pdb_topology_spread.md:98 | "Un pod pas encore prêt n'est évictable que si le nombre de pods sains atteint le minimum exigé (`currentHealthy >= desiredHealthy`)" | La condition complete exige aussi `desiredHealthy > 0` (et le pod doit etre en phase Running). Sans cela, avec `desiredHealthy == 0` un pod not-ready reste soumis a `checkAndDecrement`. `pkg/registry/core/pod/storage/eviction.go:253-258 @ origin/master` : `if pdb.Status.CurrentHealthy >= pdb.Status.DesiredHealthy && pdb.Status.DesiredHealthy > 0 {`. Sans impact sur le scenario decrit (desiredHealthy = 2). |
| IMPRECISE | docs/kubernetes/deployment/pdb_topology_spread.md:230 | "Un `selector: {}` hérité d'un vieux manifest gèle donc le drain de tout le namespace" | Le `selector: {}` fait matcher tous les pods du namespace (exact, `policy/v1/types.go:38` : "A null selector will match no pods, while an empty ({}) selector will select all pods within the namespace."), mais le "gel" depend du budget : avec `maxUnavailable: 1` le namespace entier n'autorise qu'1 eviction a la fois (drain serialise, pas bloque) ; seul un budget a zero eviction (`minAvailable` >= population, `maxUnavailable: 0`) gele. Condition non dite. Le contraste v1beta1 est exact (`policy/v1beta1/types.go:36` : "An empty selector ({}) also selects no pods"). |
| IMPRECISE | docs/kubernetes/deployment/pdb_topology_spread.md:196 | "L'anti-affinity coûte aussi en latence de scheduling sur un cluster de plusieurs centaines de nodes" | Source missing : aucun clone de la doc Kubernetes (kubernetes/website) disponible localement, la phrase n'est pas verifiable dans le code. Non validee, ordre de grandeur plausible. |

## Verifie sans ecart

- PDB et evictions (l.16-30) : `delete pod` et rolling update hors API Eviction, drain, CA, descheduler via Eviction : coherent avec `eviction.go`.
- l.34 : "l'API refuse un objet qui pose les 2" : `validation.go:54` "minAvailable and maxUnavailable cannot be both set".
- l.50 : pourcentages arrondis vers le haut pour les 2 champs : `disruption.go:869` et `:888`, `GetScaledValueFromIntOrPercent(..., true)`. 10 % sur 3 et 5 replicas donne 1 (33 % et 20 %).
- l.54-60 : les 3 ecritures donnent `desiredHealthy >= expectedPods` donc 0 eviction ; `minAvailable` entier prend `expectedCount = len(pods)` (`disruption.go:880`).
- l.75-92 klens : verdicts, conditions et ordre de tri conformes a `internal/view/pdb.go:61-76` (`ORPHAN` teste en premier, `NO-GUARD` = `DesiredHealthy == 0 && ExpectedPods >= 2`). Commandes krew conformes a `README.md:65-66`. Les 3 cas de la liste sortent bien en PERMABLOCK, le deployment casse (desired 2, current 1) en BLOCKED.
- l.98 : `unhealthyPodEvictionPolicy` defaut `IfHealthyBudget`, `AlwaysAllow` ; beta 1.27 (`v1.27.0` : `PDBUnhealthyPodEvictionPolicy: {Default: true, PreRelease: featuregate.Beta}`), GA 1.31 (`v1.31.0` : `{Default: true, PreRelease: featuregate.GA, LockToDefault: true}`).
- l.144 : semantique `maxSkew` (ecart au minimum global), exemple 5 replicas sur 3 nodes en 2/2/1 coherent avec `filtering.go:337-351`.
- l.149 : defauts du scheduler `maxSkew: 3` hostname et `maxSkew: 5` zone, `ScheduleAnyway` (`plugin.go:47-56`) ; application conditionnee a un selecteur issu de Service/RC/RS/StatefulSet (`common.go:62-75`, `helper/spread.go`).
- l.153 : `countPodsMatchSelector` saute les pods avec `DeletionTimestamp != nil` (`common.go:152`).
- l.155 : `matchLabelKeys` beta par defaut depuis 1.27, toujours beta sur master (`kube_features.go:1865-1868`).
- l.161 : `minDomains` GA en 1.30 (`v1.30.0` : `MinDomainsInPodTopologySpread: {Default: true, PreRelease: featuregate.GA, LockToDefault: true}`).
- l.174 : `filtering.go:61-64` "it treats "global minimum" as 0" sous `minDomains` ; l.176 validation `validation.go:9870` "When MinDomains is non-nil, whenUnsatisfiable must be DoNotSchedule."
- l.179 : GKE CA ne supporte pas `DoNotSchedule` (doc GKE).
- l.188 : citation exacte `core/v1/types.go:5212` "If this value is nil, the behavior is equivalent to the Honor policy." ; `nodeTaintsPolicy` nil = Ignore (`:5221`). l.190 : GA 1.33 avec `LockToDefault: true` (`kube_features.go:1924-1927`, Beta des 1.26).
- l.210 : 429 Too Many Requests (`eviction.go:464`), aucun event emis par `eviction.go`.
- l.217-227 : condition `InsufficientPods` quand `DisruptionsAllowed <= 0` (`component-helpers/apps/poddisruptionbudget/helpers.go:38-42`) ; erreur 500 "This pod has more than one PodDisruptionBudget, which the eviction subresource does not support." (`eviction.go:233`) ; PDB orphelin ignore par `getPodDisruptionBudgets` (`continue` si le selector ne matche pas).
- l.234-256 GKE : 1h de respect des PDB en surge, soak 1h par defaut, deletion forcee ; flags `--max-surge-upgrade`, `--max-unavailable-upgrade`, `--enable-blue-green-upgrade` ; blue-green double les ressources ; rollback impossible une fois l'upgrade termine.

## Tests

- Lecture du code upstream (kubernetes @ ce9710e5, tags v1.27.0, v1.30.0, v1.31.0) et de kubectl-klens @ 4866c75e : voir sources.
- Snippets YAML : non reverifies (couverts par le hook `check-code-blocks`). Commandes `gcloud` : syntaxe des flags confirmee par la doc GKE, non executees (pas d'acces cluster GKE).
- Tentative de test live dans un cluster kind v1.37.0 (PDB double, pourcentage, eviction 500) : cluster cree puis supprime, le script a ete refuse par les permissions (variable dans la commande kubectl), non rejoue. Comportements deja confirmes par le code.
- Freshness (v1.35 a v1.37) : pas de changement touchant un claim ; a noter, v1.37 ajoute des `CauseType` structures aux erreurs `Forbidden` d'eviction (PR #138003), sans effet sur l'article.

Tally: claims=46 ERROR=0 OUTDATED=0 IMPRECISE=3
