---
article: docs/monitoring/lgtm/simple_monitoring_stack.md
checked: '2026-11-29'
commit: b95aedc7ffd8b398089a385581ad0dbec6ea0d45
sources:
- repo: prometheus
  path: cmd/prometheus/main.go
  lines: 143-144, 500-501, 518-521
  ref: v3.15.0
  commit: 5241a27fe3c6983549fccc32f6e65917408c63cd
- repo: prometheus
  path: config/config.go
  lines: 175-177, 1119-1135, 1187
  ref: v3.15.0
  commit: 5241a27fe3c6983549fccc32f6e65917408c63cd
- repo: prometheus
  path: .promu.yml
  lines: tarball
  ref: origin/main
  commit: ccdfcea89903f5966d3f6b73631f1b37f907dbeb
- repo: prometheus
  path: Dockerfile
  lines: 23-31
  ref: v3.15.0
  commit: 5241a27fe3c6983549fccc32f6e65917408c63cd
- repo: prometheus
  path: discovery/file/file.go
  lines: 74-75
  ref: v3.15.0
  commit: 5241a27fe3c6983549fccc32f6e65917408c63cd
- repo: prometheus
  path: web/ui/mantine-ui/src/App.tsx
  lines: 105-110
  ref: v3.15.0
  commit: 5241a27fe3c6983549fccc32f6e65917408c63cd
- repo: alertmanager
  path: dispatch/route.go
  lines: 31-41
  ref: v0.34.1
  commit: 73c6bfe7393929211294c1954f30d8ed78e4d0ad
- repo: alertmanager
  path: examples/ha/alertmanager.yml
  lines: all
  ref: v0.34.1
  commit: 73c6bfe7393929211294c1954f30d8ed78e4d0ad
- repo: alertmanager
  path: notify/telegram/config.go
  lines: 24-48
  ref: v0.34.1
  commit: 73c6bfe7393929211294c1954f30d8ed78e4d0ad
- repo: alertmanager
  path: Dockerfile
  lines: 17-23
  ref: v0.34.1
  commit: 73c6bfe7393929211294c1954f30d8ed78e4d0ad
- repo: blackbox_exporter
  path: README.md
  lines: 254-265
  ref: v0.29.0
  commit: 0e64fec9b041487cc3b62245a8ed5afb0d22819c
- repo: grafana
  path: conf/defaults.ini
  lines: 53, 524-527
  ref: origin/main
  commit: e09ef249c60d25e6f2786122ec5cd606f9c9c44b
- repo: grafana
  path: docs/sources/setup-grafana/installation/debian/index.md
  lines: 52-65
  ref: origin/main
  commit: e09ef249c60d25e6f2786122ec5cd606f9c9c44b
- repo: netdata
  path: src/web/api/v1/api_v1_allmetrics.c
  lines: 15-26, 425-480
  ref: origin/master
  commit: 9b9ae3d5c7733312ddcc08fb74eae2a585df08ac
- repo: netdata
  path: src/exporting/prometheus/README.md
  lines: 55-112, 259
  ref: origin/master
  commit: 9b9ae3d5c7733312ddcc08fb74eae2a585df08ac
- repo: netdata
  path: packaging/docker/README.md
  lines: 69-90, 384-395, 733-762
  ref: origin/master
  commit: 9b9ae3d5c7733312ddcc08fb74eae2a585df08ac
- repo: netdata
  path: packaging/docker/run.sh
  lines: 8-130
  ref: origin/master
  commit: 9b9ae3d5c7733312ddcc08fb74eae2a585df08ac
- repo: netdata
  path: packaging/installer/kickstart.sh
  lines: 203, 3304
  ref: origin/master
  commit: 9b9ae3d5c7733312ddcc08fb74eae2a585df08ac
- repo: netdata
  path: README.md
  lines: 48, 113, 121
  ref: origin/master
  commit: 9b9ae3d5c7733312ddcc08fb74eae2a585df08ac
- repo: netdata
  path: src/go/plugin/go.d/collector/mysql/integrations/mariadb.md
  lines: 95-109
  ref: origin/master
  commit: 9b9ae3d5c7733312ddcc08fb74eae2a585df08ac
- repo: VictoriaMetrics
  path: README.md
  lines: 23, 42, 60-70
  ref: origin/master
  commit: c8fe2b5ddb966dbb6d067ec0892c02dab8795422
- repo: thanos
  path: cmd/thanos
  lines: directory listing + main.go registerSidecar/registerReceive
  ref: origin/main
  commit: a260a9bb741ef9c01e25be085fc6813cce99f3a4
unpinned: 4
---

# docs/monitoring/lgtm/simple_monitoring_stack.md

Article sans entree dans `factcheck/` : premiere verification. Date de creation de l'article : 2026-02-21 (premier commit), reecrit depuis. Les fences `yaml` et `json` ne sont pas re-verifiees a la main (hook `check-code-blocks`), mais les configs ont ete rejouees (voir Tests).

## Constats

| Severity | Line | Article | Actual |
|---|---|---|---|
| ERROR | docs/monitoring/lgtm/simple_monitoring_stack.md:1367 | "Ce qu'il ne sait pas faire, c'est répliquer ce disque, downsampler les vieilles données [...] 2 options ici : VictoriaMetrics ou Thanos." | Le downsampling de VictoriaMetrics est reserve a la version Enterprise, un lecteur qui choisit VictoriaMetrics OSS pour downsampler n'a pas la fonction. `VictoriaMetrics/README.md:60-67 @ origin/master`: "In addition, the Enterprise version includes extra features:" puis "- **Downsampling**: Reducing storage costs and increasing performance for queries over historical data." |
| ERROR | docs/monitoring/lgtm/simple_monitoring_stack.md:1371 | "aucun des deux n'est monolithique : chaque fonction est un binaire distinct, ce qui permet de scale les composants indépendamment" | Thanos est un seul binaire `thanos` avec des sous-commandes (`cmd/thanos/` ne contient que `thanos`, `registerSidecar(app)`, `registerReceive(app)` dans `cmd/thanos/main.go @ origin/main`). VictoriaMetrics a une version single-node (un seul binaire) en plus du cluster (vminsert/vmselect/vmstorage). `VictoriaMetrics/README.md:23 @ origin/master`: "**Deployment types**: [Single-node version](https://docs.victoriametrics.com/victoriametrics/single-server-victoriametrics/) and [Cluster version](https://docs.victoriametrics.com/victoriametrics/cluster-victoriametrics/)". Seul le mode cluster / les modes de deploiement de Thanos (Receive, Query, Store...) se deploient en composants separes, via la meme image/binaire. |
| OUTDATED | docs/monitoring/lgtm/simple_monitoring_stack.md:376 | "Deux helpers netdata sont également disponibles. `&types=yes` [...] `&help=yes`" + sortie d'exemple avec `# COMMENT ...` et `# COMMENT TYPE ...` (L380-384) | Sur Netdata v2.13.0 les 2 parametres sont ignores (sortie identique byte a byte, hash md5 des lignes `#` identique avec/sans), les lignes `# HELP` et `# TYPE` sont toujours emises et il n'y a plus de ligne `# COMMENT`. Le flag `types` a disparu du code entre v1.45.0 (2024-03-21, `PROMETHEUS_OUTPUT_TYPES` present) et v1.47.0 (2024-08-22, absent). Table des options parsees, `src/web/api/v1/api_v1_allmetrics.c:18-26 @ origin/master`: `{ "names", ...}, { "timestamps", ...}, { "variables", ...}, { "oldunits", ...}, { "hideunits", ...}` (ni `help` ni `types`). Sortie reelle: `# HELP netdata_system_cpu_percentage_average Total CPU utilization` / `# TYPE netdata_system_cpu_percentage_average gauge`. |
| OUTDATED | docs/monitoring/lgtm/simple_monitoring_stack.md:63 | "fonctionne actuellement sous Linux, FreeBSD et qui est également accessible sous container Docker" | L'agent tourne aussi sous macOS et Windows. `netdata/README.md:48 @ origin/master`: "Platforms-Linux%20%7C%20macOS%20%7C%20FreeBSD%20%7C%20Windows" (badge) et L113 "Runs on servers, cloud, Kubernetes, Windows, macOS and edge devices". |
| OUTDATED | docs/monitoring/lgtm/simple_monitoring_stack.md:215 | "A l'heure où j'écris, il s'agit de la **3.15.0**" (aussi L193, L218, L1288) ; Alertmanager "la **0.34.1**" (L978, L1300) ; blackbox 0.29.0 (L828, L1310) ; Grafana 13.2.4 (L465, L1317) | Versions depassees au 2026-11-29 (le texte dit "la dernière version"). Prometheus v3.15.1 (2026-10-21) et v3.16.0 (2026-11-05) ; Alertmanager v0.35.1 (2026-11-24, `cc2a702d3833dcdb115465827b2820cdef8a0a38`) ; blackbox_exporter v0.29.1 (2026-10-21, `ad91668339ca265f460c23fc422a27ba6d788db9`) ; Grafana v13.2.7 et v13.3.2 (2026-11-24, `b8e90ef2a99c8629339e7233a7a813456d87c075`). Les configs restent valides avec les versions epinglees (testees). Le bandeau "Versions des logiciels" (L12) couvre partiellement. |
| OUTDATED | docs/monitoring/lgtm/simple_monitoring_stack.md:873 | log blackbox `ts=2020-04-06T01:59:18.302197375Z caller=main.go:119 module=icmp target=... level=error msg="Error listening to socket" err="listen ip4:icmp 0.0.0.0: socket: operation not permitted"` | Format go-kit `ts=/caller=` abandonne: blackbox_exporter utilise `promslog` depuis v0.26.0 (`main.go:38 @ v0.29.0`: `"github.com/prometheus/common/promslog"`), la ligne reelle commence par `time=... level=ERROR source=icmp.go:... msg="Error listening to socket"`. Le message d'erreur lui-meme existe toujours: `prober/icmp.go:153 @ v0.29.0`: `logger.Error("Error listening to socket", "err", err)`. |
| IMPRECISE | docs/monitoring/lgtm/simple_monitoring_stack.md:846 | "il lui faut le droit d'ouvrir un socket raw. 2 solutions : ajouter une Capability [...] ou la poser directement sur le binaire" | Il y a une 3e voie, sans capability: un groupe dans `net.ipv4.ping_group_range` (ping non privilegie, socket `udp4`). `blackbox_exporter/README.md:256-257 @ v0.29.0`: "*Linux*: either a user with a group within `net.ipv4.ping_group_range`, the `CAP_NET_RAW` capability or the root user is required." Aussi: l'unit `blackbox_exporter` editee par `systemctl edit --full` (L852) n'est jamais creee dans l'article. |
| IMPRECISE | docs/monitoring/lgtm/simple_monitoring_stack.md:1194 | "une trentaine de fichiers (MySQL, PostgreSQL, HAProxy, Kubernetes, certificats...)" | `https://rules.jdelgado.fr/rules.json` liste 41 fichiers (`aerospike.records.yml` ... `zookeeper.rules.yml`), soit une quarantaine. Lecture du 2026-11-29, repo source non pinne. |
| IMPRECISE | docs/monitoring/lgtm/simple_monitoring_stack.md:1256 | "les ports d'administration n'écoutent que sur `127.0.0.1`" | Dans le `compose.yaml` ci-dessous, Grafana est publie sur toutes les interfaces (`- 3000:3000`, L1321) et Netdata, en `network_mode: host`, ecoute sur 0.0.0.0:19999. Seuls Prometheus, Alertmanager et blackbox sont lies a `127.0.0.1`. |
| IMPRECISE | docs/monitoring/lgtm/simple_monitoring_stack.md:1212 | `install -m 600 -o prometheus -g prometheus /dev/null /etc/alertmanager/telegram_token` (puis `bot_token_file` dans le compose, volume `./alertmanager:/etc/alertmanager:ro`) | Vrai en bare metal (user `prometheus`). Dans le compose le container tourne en `nobody`: `alertmanager/Dockerfile:17 @ v0.34.1`: "USER       nobody". Un fichier 600 appartenant a un autre uid cote hote n'est pas lisible: le token doit etre lisible par uid 65534 ou le compose doit le passer autrement. |
| IMPRECISE | docs/monitoring/lgtm/simple_monitoring_stack.md:69 | "C'est lui qui va scraper l'exporter (Netdata) [...], stocker les métriques récupérées et les agréger" | Prometheus n'agrege rien tout seul (il faut des recording rules, absentes de la stack); le texte contredit L1367 ("downsampler" impossible). Formulation lache, sans impact sur les commandes. |
| IMPRECISE | docs/monitoring/lgtm/simple_monitoring_stack.md:106 | "il fallait utiliser OpenTSDB en backend en plus de InfluxDB si nous souhaitions utiliser ce dernier avec Netdata" | Source missing: non valide (justification historique de l'auteur, aucune source dans le repo Netdata lu). |
| IMPRECISE | docs/monitoring/lgtm/simple_monitoring_stack.md:751 | "le redémarrage de prometheus peut durer plusieurs minutes avec la reprise des WAL" | Source missing: non valide (depend de la taille du WAL, aucun chiffre ni citation de code). |

## Affirmations verifiees sans ecart (extrait, source)

- Defaults globaux: `scrape_interval` et `evaluation_interval` 1 minute, timeout 10s (L296-298, L334-336). `config/config.go:175-177 @ v3.15.0`: `ScrapeInterval:     model.Duration(1 * time.Minute),` / `ScrapeTimeout:      model.Duration(10 * time.Second),` / `EvaluationInterval: model.Duration(1 * time.Minute),`.
- `--storage.tsdb.path` defaut `data/` (L252): `Default("data/").StringVar(&cfg.serverStoragePath)`. Alertmanager `--storage.path` defaut `data/` (L1003): `Default("data/")` dans `cmd/alertmanager/main.go:52 @ v0.34.1`.
- Archive Prometheus >= 3.0: `.promu.yml` tarball `files: documentation/examples/prometheus.yml, LICENSE, NOTICE` + binaires `prometheus`, `promtool` (L234-236). Alertmanager: `examples/ha/alertmanager.yml, LICENSE, NOTICE` (contenu identique au bloc L1022-1037, hors commentaires).
- Retention: defaut 15d (`defaultRetentionString   = "15d"`), flags `[DEPRECATED]` dans v3.15.0 (`main.go:518`) au profit de `storage.tsdb.retention.time/size`, rechargeable (L1354-1365). YAML teste avec `promtool check config`.
- Docker: image Prometheus `VOLUME [ "/prometheus" ]`, `USER nobody` (L196); Alertmanager `VOLUME [ "/alertmanager" ]`.
- Defauts route Alertmanager: `GroupWait: 30 * time.Second, GroupInterval: 5 * time.Minute, RepeatInterval: 4 * time.Hour`, `GroupBy: map[model.LabelName]struct{}{}` (L1064-1065, L1046-1048).
- Telegram: `DefaultTelegramConfig` = `VSendResolved: true`, `Message: {{ template "telegram.default.message" . }}`, `ParseMode: "HTML"`; champs `bot_token_file`, `chat_id` (int64). `alertmanager-bot`: archive (API GitHub `archived=true`), dernier tag 0.4.3 le 2021-01-11 (L1199-1201).
- Prometheus UI: menu "Target health" (`App.tsx:107`), L402.
- `file_sd` chemins relatifs resolus par rapport au dossier du fichier de config: `SetDirectory` / `cfg.SetDirectory(filepath.Dir(filename))` (L775). `metrics_path` avec `?` encode: `Path: t.labels.Get(model.MetricsPathLabel), RawQuery: params.Encode()` dans `scrape/target.go:261-262` (L367).
- Netdata: commande `docker run` identique a la doc officielle (image `netdata/netdata`, l'article epingle `:stable`), `--dont-wait` alias de `--non-interactive` (`"--dont-wait"|"--non-interactive") INTERACTIVE=0 ;;`), PGID et DOCKER_HOST auto-detectes avec le socket monte, proxy sans socket monte (`packaging/docker/README.md:739-762`), `DOCKER_USR` (`[ "${DOCKER_USR}" = "root" ] && return 0`), `source=average` par defaut (`global_exporting_options = EXPORTING_SOURCE_DATA_AVERAGE | EXPORTING_OPTION_SEND_NAMES`), `variables` et `oldunits` acceptes, `oldunits=yes` renomme en `MB` (teste), port 19999.
- Grants MySQL / MariaDB >= 10.5.9 `SLAVE MONITOR` (L682-683): `mariadb.md:103-109 @ origin/master`.
- Grafana: `http_port = 3000`, `admin_user = admin`, `admin_password = admin`; depot apt et cle `gpg-full.key` identiques a la doc (L478-485); chemin Connections > Data sources.
- Noms de metriques Netdata utilises dans les regles (`netdata_system_cpu_percentage_average{dimension="idle"}`, `netdata_system_ram_MiB_average` dimensions free/used/cached/buffers, `netdata_disk_space_GiB_average{family="/",dimension="avail"}`) : presents dans la sortie reelle de Netdata v2.13.0.
- Metriques blackbox (`probe_success`, `probe_http_status_code`, `probe_ssl_earliest_cert_expiry`, `probe_tls_version_info`, ...) presentes en sortie reelle de v0.29.0 (la sortie d'exemple L929-946 est une ancienne version, noms toujours valides; v0.29.0 en ajoute d'autres).
- Exporters tableau L1388-1393: seul `cisco_exporter` est archive (API GitHub), confirme "(archivé)"; les autres ne le sont pas.

## Tests

- `promtool check config` (prom/prometheus:v3.15.0, docker --rm) sur un `prometheus.yml` assemble depuis l'article (global, rule_files, alerting, storage.tsdb.retention, jobs node SSL / node file_sd / HTTP avec relabel): `SUCCESS: prometheus.yml is valid prometheus config file syntax` (seul warning: `netdata.json` absent du container, attendu).
- `promtool check rules` sur `alert.rules.yml` et le bloc `netdata.rules.yml` (4 regles): `SUCCESS: 1 rules found` et `SUCCESS: 4 rules found`, sortie identique a celle du bloc L1129-1132.
- `amtool check-config` (prom/alertmanager:v0.34.1) sur le receiver Telegram avec `bot_token_file` + `chat_id`: `Checking 'am.yml'  SUCCESS`.
- Netdata v2.13.0 en container (netdata/netdata:stable): `/api/v1/allmetrics?format=prometheus&source=average` avec et sans `&types=yes`, `&help=yes`, `&types=no&help=no`: meme sortie (hash identique), `# HELP`/`# TYPE` toujours presents, aucune ligne `# COMMENT`. `&oldunits=yes`: `netdata_system_ram_MB_average`. Defaut: `netdata_system_ram_MiB_average`. Noms et dimensions des regles confirmes.
- blackbox_exporter v0.29.0 en container: `/probe?target=https://example.com&module=http_2xx` retourne les metriques citees; `module=icmp` sur 127.0.0.1 en root: `probe_success 1`.
- Grafana 13.2.4 en container avec le fichier de provisioning de l'article monte dans `/etc/grafana/provisioning`: `GET /api/datasources` retourne la datasource `Prometheus` (`isDefault: true`), `admin:admin` donne HTTP 200 sur `/api/user`.
- Non teste: unit systemd (ProtectSystem=strict etc.), `kickstart.sh` reel, reverse-proxy nginx, import des dashboards JSON (liens files.jdelgado.fr non lus), compose complet (images toutes tirees individuellement ou verifiees par tag).

Tally: claims=62 ERROR=2 OUTDATED=4 IMPRECISE=7
