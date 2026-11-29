---
article: docs/monitoring/lgtm/netobserv.md
checked: '2026-11-29'
commit: 78c31a363a04066dce909d87be7f97a23bb1408d
sources:
- repo: netobserv-operator
  path: api/flowcollector/v1beta2/flowcollector_types.go
  lines: 48-60, 136-142, 318-345, 611-640, 1140-1160, 1612-1630, 1640-1660
  ref: origin/main
  commit: 83a06aad7d07870443b46e440c6917e04a13fe36
- repo: netobserv-operator
  path: api/flowcollector/v1beta2/flowcollector_validation_webhook.go
  lines: 100-146, 406-460
  ref: origin/main
  commit: 83a06aad7d07870443b46e440c6917e04a13fe36
- repo: netobserv-operator
  path: internal/pkg/manager/status/status_manager.go
  lines: 120-170, 325-362
  ref: origin/main
  commit: 83a06aad7d07870443b46e440c6917e04a13fe36
- repo: netobserv-operator
  path: internal/controller/consoleplugin/consoleplugin_objects.go
  lines: 389-432
  ref: 2.0.1-community and origin/main
  commit: 83a06aad7d07870443b46e440c6917e04a13fe36
- repo: netobserv-operator
  path: internal/controller/ebpf/agent_controller.go
  lines: 320, 575-595
  ref: origin/main
  commit: 83a06aad7d07870443b46e440c6917e04a13fe36
- repo: kube-state-metrics
  path: internal/store/pod.go
  lines: '680'
  ref: origin/main
  commit: 68ffecf6254efa75aa4a03d443d8af6f6e71fbc6
unpinned: 9
---

# docs/monitoring/lgtm/netobserv.md

Article daté du 2026-11-11 (premier commit). Operator lu à 2.0.1 (version testée) et `origin/main` (2.0.2 publié le 2026-10-29, avant la date de l'article). Aucune divergence 2.0.1 vs main sur les claims vérifiés (panic `AlertManager`, `HostNetwork`, defaults CRD).

| Severity | Line | Article | Actual |
|---|---|---|---|
| IMPRECISE | docs/monitoring/lgtm/netobserv.md:37 | `# false uniquement sans trust-manager : les certificats de l'operator sont alors à fournir` | Le README du chart parle de cert-manager ET trust-manager, et `certManager.enable: false` retire aussi le `ValidatingWebhookConfiguration` du chart (le template est entouré de `{{ if .Values.certManager.enable }}`). Le commentaire laisse croire que seul trust-manager est en jeu. `helm/README.md` @ origin/main : "If you don't want to use Cert-manager and Trust-manager, you need to provide certificates by other means: refer to [TLS.md]". `helm/templates/admissionregistration.k8s.io_v1_validatingwebhookconfiguration_netobserv-validating-webhook-configuration.yaml:2` @ origin/main : `{{ if .Values.certManager.enable }}` |
| IMPRECISE | docs/monitoring/lgtm/netobserv.md:326 | "la colonne `WARNINGS` ... liste ceux du webhook de l'operator" (aussi l. 330 "le webhook se déclenche") | Les warnings de la colonne viennent de la condition `ConfigurationIssue`, calculée in-process par le status manager (`fc.Validate`), pas d'un appel au webhook d'admission : ils s'affichent donc même sans webhook (cas `certManager.enable: false` ci-dessus). La logique de validation est la même que celle du webhook. `internal/pkg/manager/status/status_manager.go:342-347` @ origin/main : `warnings, err := fc.Validate(ctx, fc)` puis `Type:    ConditionConfigurationIssue, Reason:  "Warnings"` |
| IMPRECISE | docs/monitoring/lgtm/netobserv.md:263 | "des nodes à plus de 200k connexions suivies dépassent `cacheMaxFlows: 120000`, ce qui force des flush anticipés" ; "le tableau de la doc de l'operator" | Source missing pour le lien connexions suivies / flows en cache (le CRD parle de "flows in an aggregate", pas de connexions, et un flow agrégé n'est pas une entrée conntrack). Le flush anticipé est bien le comportement documenté : `flowcollector_types.go:335` @ origin/main : "`cacheMaxFlows` is the maximum number of flows in an aggregate; when reached, the reporter sends the flows." Le tableau 250 nodes (sampling 50, 1600Mi, Kafka, 18 replicas) existe mais dans `config/openshift/olm/description.md` (description OLM, section "Resource considerations"), pas dans docs/ : valeurs confirmées. |
| IMPRECISE | docs/monitoring/lgtm/netobserv.md:17 | "`pod_flow_egress_flows_count` sur GKE Dataplane V2 ... destination `world` qui inclut aussi les IP privées du VPC" ; l. 113 "plage de services par défaut de GKE (`34.118.224.0/20`)" | Source missing : pas de clone de la doc GKE, ces 3 faits (nom de la métrique Dataplane V2, `world` incluant le VPC privé, CIDR de services par défaut) ne sont pas validés. Seul le recoupement `34.118.224.0/20` dans `34.64.0.0/10` de `goog.json` est confirmé (la plage ressemble bien à une plage publique Google). |

## Claims confirmés (non listés ci-dessus)

- Les 3 CRD, `FlowCollector` singleton nommé `cluster` (`config/crd/singleton_in_flowcollectors.yaml` : `"pattern": "^cluster$"`), `FlowCollectorSlice`.
- Agent dans `<namespace>-privileged` (`EBPFPrivilegedNSSuffix = "-privileged"`), `HostNetwork: true, // HostNetwork needed for TC programs, regardless of the connection with FLP`.
- Mode `Service` par défaut, `Direct` avertit à `n >= 15`, message exact `The number of nodes is bigger than the recommendation for deployment model "Direct"`; `UseHostNetwork()` ne vaut `true` qu'en `Direct`.
- Defaults CRD : `sampling` 50, `cacheActiveTimeout` 15s, `cacheMaxFlows` 120000, `tlsType` `Auto`, `excludeInterfaces` `lo`; `0 or 1 means all packets are sampled`.
- `TC_ATTACH_MODE` défaut `tcx`, ancres `TCX_ATTACH_ANCHOR_*` défaut `none`, valeur `head` valide, présentes en v2.0.0 et v2.0.1 de l'agent.
- `install.prom-stack` et `install.loki` à `false`; CRD `flowcollectors` = 492744 octets (~481 KiB) à 2.0.1 contre la limite 256 KiB.
- `includeList` / `additionalIncludeList` exclusifs ("If `includeList` is set, `additionalIncludeList` is ignored"); `autoDetect` remplace `openShiftAutoDetect` ("Deprecated: use `autoDetect` instead").
- Subnet labels : première correspondance gagne (`applySubnetLabel` retourne au premier CIDR) et le champ `DstSubnetLabel` est absent quand aucun label (`if lbl != ""`), donc `Absence` = internet et `dst_class=""`.
- FlowMetric : préfixe `netobserv_`, `direction: Egress` = `FlowDirection` `1|2` (2 = Inner), filtres même clé en OU (`For a given key, all related filters are OR'ed`), `Equal` renvoie `false` si champ absent, `NotEqual` = négation de `Equal`, namespace = operands namespace, colonne `Cardinality` / condition `CardinalityWarning`, requête `count({__name__=~"netobserv.*"}) by (__name__)` citée dans la doc.
- `checkMetricUpdate` : unregister puis `Register`, échec seulement loggé `error in prometheus.Register: %v`.
- `netobserv_agent_sampling_rate` et la formule de normalisation (HealthRules.md:123).
- 12 templates de health rules (`PacketDropsByDevice` ... `TLSInsecureVersion`), `NetObservNoFlows` désactivable par `disableAlerts`, les 2 messages de warning (`networkPolicy` et `requires enabling at least one metric from this list`), `operator.installNetworkPolicy` -> `OPERATOR_NETWORK_POLICY`.
- Console : `standalone`, `Manual` + `AlertManager *AlertManagerQuerierManual` optionnel déréférencé sans test (`consoleplugin_objects.go:422-423`, identique à 2.0.1 et main) donc panic; mode `Auto` ne configure que OpenShift; port 9001 par défaut; `PluginName = "netobserv-plugin"`.
- `priorityClassName` sous `spec.agent.ebpf.advanced.scheduling`; `kube_pod_info` a le label `host_network`; `kube_daemonset_status_number_unavailable` existe; daemonset `netobserv-ebpf-agent`.
- Tableau de sizing 250 nodes (voir ligne IMPRECISE ci-dessus); `Network Observability.json` ne contient aucun `netobserv_` (Loki, `rate({ app=`).
- Plages Google : `cloud.json` est entièrement inclus dans `goog.json` (0 préfixe IPv4 hors inclusion), `34.35.0.0/16` présent dans `cloud.json`, `142.250.0.0/15` présent tel quel dans `goog.json`, 1058 + 132 préfixes IPv4 (soit plus d'un millier de lignes).

## Non vérifiable (mesures et état du cluster de l'auteur, comptés dans unpinned)

- Chiffres de mesure (6,68 GiB / 1,62 GiB / 2,45 GiB, ratios cAdvisor, 1,1 %, ~10 000 / ~7 000 séries, 1m CPU, 28-60 Mi).
- Cause de la disparition de série (non confirmée par l'article lui-même) et "cinquantaine de fois par heure".
- ValidatingAdmissionPolicy, ResourceQuota `system-node-critical` sur GKE, raisonnement "head avant Cilium".

## Tests

- `promtool check rules` (prom/prometheus:v3.5.0, docker --rm) sur les 7 expressions PromQL de l'article (sampling, softirq, ratio cAdvisor, `unless on`, part par namespace, alerte DaemonSet, `count({__name__=~...})`) : `SUCCESS: 7 rules found`. Variable Grafana `$__rate_interval` non testée.
- Téléchargement de `cloud.json` et `goog.json` (creationTime 2026-11-29) et calcul d'inclusion des CIDR avec `ipaddress` (uv run python -I) : résultats ci-dessus.
- Les snippets YAML sont couverts par le hook `check-code-blocks`, non rejoués. Le FlowCollector n'a pas été appliqué (pas de cluster).
- Fraîcheur : tag operator 2.0.2 publié le 2026-10-29 (diff 2.0.1..2.0.2 : changements non liés aux claims, `informerCacheProxy` experimental, `ScrapeInterval` ServiceMonitor, métrique `filtered_packets_total`). `tested_with` reste vrai pour 2.0.1; le chart actuel pointe 2.0.2.

Tally: claims=64 ERROR=0 OUTDATED=0 IMPRECISE=4
