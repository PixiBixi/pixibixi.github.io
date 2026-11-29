---
title: "Wiki SRE : Kubernetes, Linux, Terraform, Cloud"
description: Wiki SRE/Platform Engineer - Linux, Kubernetes, Cloud, CI/CD, Monitoring. Plus de 250 articles pratiques en français.
template: home.html
---

<!-- markdownlint-disable-next-line MD025 -->
# Wiki SRE - Kubernetes, HAProxy, Linux, Terraform

226 articles, du mémo de 10 lignes au tutoriel complet : commandes
copy-pasteable, configs qui tournent vraiment et les gotchas croisés en route.

Le wiki existe depuis 2017, au départ pour ne pas refaire deux fois la même
recherche. Plus de contexte sur la page [À propos](about.md). Une question ?
contact+wiki[at]jdelgado[dot]fr

Le plan complet est ci-dessous, sinon la recherche fait le job.

## Linux

### Fondamentaux

- [Rappel des commandes de base](linux/fundamentals/base_commands.md)
- [Rappel sur le cron](linux/fundamentals/cron.md)
- [VIM: L'editeur de texte de la mort](linux/fundamentals/vim.md)
- [curl: La commande à tout faire](linux/fundamentals/curl.md)

### Ligne de commande

- [La commande find](linux/cli/find.md)
- [Mémo sur la commande IP](linux/cli/ip.md)
- [Dotfiles](linux/cli/confrc.md)
- [Commande ss sous Linux : lister ports ouverts et connexions](linux/cli/ss.md)
- [Configurer correctement son hostname](linux/cli/define_hostname.md)
- [Personnaliser ton motd](linux/cli/motd.md)
- [Simuler des conditions réseau sur Linux](linux/cli/limit_bandwidth.md)
- [Apprendre à se servir de git](linux/cli/git/git.md)
- [Réduire la taille de son repository Git](linux/cli/git/rework_files.md)
- [tmux](linux/cli/tmux.md)
- [Remplacer les commandes de base Linux](linux/cli/replace_base_commands.md)
- [DFC, la commande DF en plus](linux/cli/dfc.md)
- [sed : chercher et remplacer en CLI](linux/cli/sed.md)

### Shell & scripting

- [Liste de commandes utiles assez avancées](linux/shell/useful_commands.md)
- [Ecrire son script bash](linux/shell/write_bash_scripts.md)
- [Astuces bash](linux/shell/tips_bash.md)
- [Astuces zsh](linux/shell/tips_zsh.md)
- [Lenteurs oh-my-zsh : mesure, forks et compdump](linux/shell/debug_slowness_ohmyzsh.md)
- [Un template pour un script bash](linux/shell/template_bash_script.md)

### Sécurité

- [Générer une clé SSH au format RFC 4716](linux/security/pubkey_rfc4716.md)
- [Désactiver les patchs de sécurité Meltdown & co](linux/security/disable_patches.md)
- [Apprendre à se servir d'ipset](linux/security/ipset.md)
- [Installer et configurer RKHunter](linux/security/rkhunter.md)
- [Installer et configurer Logwatch](linux/security/logwatch.md)
- [Hardening simple du serveur SSH](linux/security/hardening_sshd.md)
- [Installer et configurer PortSentry](linux/security/portsentry.md)
- [Whitelister une série d'IP à l'aide d'ipset et iptables](linux/security/whitelist_ip.md)
- [Logger les actions SSH utilisateurs simplement](linux/security/ssh_log_commands.md)
- [Chrooter un utilisateur en SFTP ou en SSH](linux/security/sftp.md)
- [Améliorer la vitesse de connexion à votre serveur SSH](linux/security/ssh_improve_speed.md)
- [Améliorer la sécurité des mots de passe par défaut](linux/security/password_pam.md)
- [Configurer des notifications Slack pour SSH](linux/security/slack_notifications_ssh.md)
- [Configurer des notifications Telegram pour SSH](linux/security/telegram_notifications_ssh.md)
- [Lister tous les certificats émis](linux/security/issued_crt.md)
- [Énumérer les sous-domaines avec subfinder](linux/security/subfinder.md)

### Réseau

- [Installer et configurer son VPN OpenVPN](linux/networking/openvpn.md)
- [Configurer son serveur OpenVPN pour de l'IPv6](linux/networking/openvpn_v6.md)
- [Augmenter le buffer de sa carte réseau](linux/networking/buffer_nic.md)
- [Effectuer un Speedtest depuis son serveur](linux/networking/speedtestcli.md)

### Stockage

- [Création de RAID logiciels avec mdadm](linux/storage/create_raid.md)
- [Étendre à chaud sa partition root](linux/storage/extend_partition.md)

### systemd

- [Créer son service systemd](linux/systemd/create_unit.md)

### Avancé

- [Exploration poussée des systèmes de fichiers sysfs & procfs](linux/advanced/understand_sysfs_procfs.md)
- [strace : tracer les appels système](linux/advanced/strace.md)
- [Mitigation DDoS L7](linux/advanced/lock_ddos.md)
- [Déplacer un processus dans un tmux](linux/advanced/move_process_to_tmux.md)
- [Troubleshooting GRUB](linux/advanced/troubleshooting_grub.md)

### Astuces & divers

- [Mise à jour automatique de ses paquets](linux/misc/autoupgrade.md)
- [Télécharger ses sous-titres en ligne de commande](linux/misc/subs.md)
- [Gagner de la place en supprimant les locales inutiles](linux/misc/locales.md)
- [Enlever les paquets « rc » sur dpkg](linux/misc/rc_package.md)
- [Ajouter de la couleur à sa commande man](linux/misc/mancolor.md)
- [Trouver les options de compilation du kernel](linux/misc/find_kernel_options.md)
- [Réinitialiser son mot de passe root](linux/misc/forgot_root_password.md)
- [Convertir des .bin en .iso](linux/misc/convert_bin_to_iso.md)
- [Monter une image ISO : Linux, Windows et macOS](linux/misc/mount_iso.md)
- [Obtenir des informations sur vos PDF](linux/misc/info_about_pdf.md)
- [Installer Ruby](linux/misc/install_ruby.md)

### Autres distributions

- [Ajouter un utilisateur au groupe wheel](linux/bsd/wheel_group.md)
- [Ajouter les repositories EPEL](linux/centos/add_epel_repositories.md)

## Kubernetes

### CLI & outillage

- [Commandes utiles pour K8s](kubernetes/cli/useful_commands.md)
- [Kubernetes : Commandes Avancées](kubernetes/cli/advanced_commands.md)
- [Mes meilleurs plugins Krew](kubernetes/cli/krew_plugins.md)
- [Manage son $KUBECONFIG](kubernetes/cli/kubeconfig.md)
- [Outils pour mieux gérer K8s](kubernetes/cli/tools.md)

### Déploiement

- [Golang : Définir automatiquement son GOMEMLIMIT/GOMAXPROCS](kubernetes/deployment/gomaxprocs_gomemlimit_kubernetes.md)
- [Spegel : Un OCI registry cache stateless](kubernetes/deployment/local_image_cache.md)
- [ValidatingAdmissionPolicy : admission control sans webhook](kubernetes/deployment/validating_admission_policy.md)
- [StatefulSet - podManagementPolicy : OrderedReady vs Parallel](kubernetes/deployment/statefulset_pod_management_policy.md)
- [PDB et topology spread : ne pas bloquer un upgrade de node pool](kubernetes/deployment/pdb_topology_spread.md)
- [CPU throttling sur Kubernetes : quota CFS, QPS et rightsizing](kubernetes/deployment/cpu_throttling.md)
- [NodeLocal DNSCache : conntrack, ndots, mesure et alerting SLI](kubernetes/deployment/node_local_dns.md)

### ArgoCD

- [Créer son service account ArgoCD](kubernetes/argocd/argocd_sa.md)
- [ArgoCD ApplicationSet : générateurs, template et politique de suppression](kubernetes/argocd/applicationset.md)
- [ArgoCD : Sync Waves & Hooks](kubernetes/argocd/sync_waves.md)
- [ArgoCD : Sync Options](kubernetes/argocd/sync_options.md)

### Operators

- [Comment rollout restart un composant Strimzi](kubernetes/operator/strimzi/rollout_strimzi.md)
- [Alerting Strimzi : disque, MirrorMaker 2, reconciliation et brokers](kubernetes/operator/strimzi/alerting.md)
- [Kafka authorization sur Strimzi : ACLs, superUsers, listeners et deny-by-default](kubernetes/operator/strimzi/authorization.md)
- [External Secrets Operator : alerting sur la sync, refreshInterval et HA du controller](kubernetes/operator/external-secrets/sync_alerting.md)
- [Opérateur Tailscale en production : ProxyClass, peer relays et pièges du chart](kubernetes/operator/tailscale/operator.md)

### Troubleshooting

- [Resize les PVC de son StatefulSet : cascade orphan et pièges](kubernetes/troubleshooting/resize_pvc_statefulset.md)
- [Cilium conntrack plein : diagnostic, dimensionnement et alerting](kubernetes/troubleshooting/cilium_conntrack.md)
- [Debug son ServiceAccount Kubernetes](kubernetes/troubleshooting/troubleshooting_sa.md)

### Rancher & RKE

- [Reset son password Rancher](kubernetes/rancher/reset_password.md)
- [Bootstrap rapidement son cluster](kubernetes/rke/bootstrap_cluster.md)
- [Récupérer son fichier rkestate](kubernetes/rke/recover_rkestate.md)

## Bases de données

### MySQL / MariaDB

- [Créer son cluster Galera](databases/mysql/galera_gluster.md)
- [MySQL : Commandes avancées](databases/mysql/advanced_commands.md)
- [Debug d'une réplication primaire/réplica](databases/mysql/troubleshooting/replication_slave.md)
- [Gérer ses users MySQL](databases/mysql/users.md)
- [Restaurer la DB système MySQL](databases/mysql/db_mysql.md)
- [Générer des INSERT INTO depuis un SELECT](databases/mysql/troubleshooting/generate_insert_into.md)

### PostgreSQL

- [Upgrade sa version de PostgreSQL](databases/postgres/upgrade_version.md)
- [PostgreSQL Replication](databases/postgres/postgresql_replication.md)
- [Postgres : les commandes qui servent](databases/postgres/commands.md)
- [CDC sur CloudNativePG : accès, rétention WAL et monitoring](databases/postgres/cnpg_cdc.md)

### Aerospike

- [Aerospike sur Kubernetes : stop-writes, prédiction, connexions et backups](databases/aerospike/monitoring.md)

### Redis

- [Déployer un Redis en High Availability](databases/redis/cluster_ha.md)
- [Décoder une fonction Redis](databases/redis/decode_function.md)
- [Redis : timeout, tcp-keepalive et pconnect PHP](databases/redis/timeouts.md)

### Memcached

- [Memcached : debug et commandes utiles](databases/memcached/misc_commands.md)

### Elasticsearch

- [Log des slow queries de Elasticsearch](databases/elasticsearch/log_slow_queries.md)

### MongoDB

- [MongoDB : dumper et réimporter les indexes seuls](databases/mongodb/dump-import-indexes.md)

## Cloud

### Google Cloud

- [Suivre l'upgrade de son cluster GKE](cloud/gcloud/gke_upgrades.md)
- [Commandes utiles pour la CLI Gcloud](cloud/gcloud/gcloud_commands.md)
- [Spot sur GKE : node pools, scheduling et workloads éligibles](cloud/gcloud/spot_nodes.md)
- [GKE Workload Identity : lier un KSA à un GSA sans clé JSON](cloud/gcloud/workload_identity.md)
- [Network tiers GCP sur GKE : routage, coût d'egress et bascule](cloud/gcloud/network_tiers.md)
- [GKE ComputeClass : fallback Spot, on-demand, ARM et pods Pending](cloud/gcloud/compute_classes.md)
- [Trafic inter-zone GKE : billing, attribution et réduction](cloud/gcloud/inter_zone_traffic.md)
- [GKE - Capacité réelle des nodes](cloud/gcloud/gke_node_capacity.md)

### AWS

- [Glossaire du vocabulaire AWS](cloud/aws/glossaire.md)
- [Decoder un message d'erreur AWS](cloud/aws/decode_error_aws.md)
- [AWS : CLI](cloud/aws/cli.md)

### Azure

- [EphemeralDisks : comment faire ?](cloud/azure/ephemeral_disks.md)
- [Limitations AKS](cloud/azure/aks_limitations.md)
- [Commandes utiles pour la CLI Azure](cloud/azure/misc_commands.md)

## Monitoring & observabilité

### Stack LGTM

- [Netdata, Prometheus et Grafana : une stack de monitoring simple et puissante](monitoring/lgtm/simple_monitoring_stack.md)
- [Grafana Alloy : migration Promtail, pipelines et alerting Mimir](monitoring/lgtm/alloy.md)
- [Thanos at scale : archi, perf et FinOps](monitoring/lgtm/thanos.md)
- [Les caches Thanos : mutualisation, dimensionnement et facture](monitoring/lgtm/thanos-cache.md)
- [La concurrence de lecture Thanos : amplification, gates et diagnostic](monitoring/lgtm/thanos-query-concurrency.md)
- [Les slow queries Thanos : slow log, tracing et tail sampling](monitoring/lgtm/thanos-slow-queries.md)
- [Migrer Grafana vers Grafana Cloud : datasources, alerting et convergence](monitoring/lgtm/grafana-cloud-migration.md)
- [Datasource Grafana sur Thanos : incremental querying, cache et provisioning](monitoring/lgtm/grafana_datasource_perf.md)
- [Alertmanager sans spam : routing, inhibition et notifications Slack](monitoring/lgtm/alertmanager.md)
- [Alertes de workload Kubernetes : replicas, severity, routage et tests](monitoring/lgtm/workload_alerting.md)
- [Recording rules : nommage, joins, federation et tests](monitoring/lgtm/recording_rules.md)
- [NetObserv sans Loki : egress internet par namespace, FlowMetric, sampling et coût](monitoring/lgtm/netobserv.md)
- [Cloudprober : probes HTTP, DNS et ping, traces OTel et alerting](monitoring/lgtm/cloudprober.md)
- [Générer des alertes depuis Loki](monitoring/lgtm/loki_alerting.md)
- [node_exporter en production : métriques textfile, collectors tcpstat et ethtool, limite CPU](monitoring/lgtm/custom_metrics_nodeexporter.md)
- [Quelques tips pour la stack LGTM](monitoring/lgtm/tips_lgtm.md)

### Autres outils

- [VictoriaMetrics cluster : gain RAM, facture CPU et pièges de dimensionnement](monitoring/victoriametrics.md)
- [Choisir son backend de logs](monitoring/logs/log-backends.md)
- [Choisir son collecteur de logs](monitoring/logs/log-collectors.md)
- [Munin : l'outil de supervision sans fioritures](monitoring/munin.md)
- [Les outils eZ Server, des outils simple de supervision](monitoring/eztools.md)
- [Configurer des notifications Slack pour check_mk](monitoring/check_mk/add_slack_notification.md)

## Automatisation

### Terraform

- [Cheatsheet terraform](automation/terraform/cheatsheet.md)
- [Tools Terraform indispensables](automation/terraform/tools.md)
- [Accélerer Terraform](automation/terraform/speedup.md)
- [Terragrunt : structure du monorepo, dépendances et orchestration en CI](automation/terraform/terragrunt.md)

### Ansible

- [Automatisation des taches avec ansible](automation/ansible/ansible.md)
- [Ansible : Tips](automation/ansible/ansible_tips.md)
- [Réutilisation de variables ansible entre différentes tâches](automation/ansible/ansible_reuse_variable.md)

### Makefile

- [Makefile : cibles, dépendances de fichiers et auto-documentation](automation/misc/makefile.md)

## CI/CD

### GitHub Actions

- [Durcir une CI GitHub Actions : workflows, dépendances et releases](ci-cd/github/hardening.md)
- [CI GitHub Actions pour un projet Go](ci-cd/github/go-ci.md)
- [GoReleaser : binaires multi-arch, images OCI et charts Helm](ci-cd/github/goreleaser.md)
- [Cocogitto, le couteau suisse du versioning multi-langages](ci-cd/github/cocogitto.md)
- [Renovate : valider la config, managers et forks](ci-cd/github/renovate-config.md)
- [Renovate et les modules Go : majeures, contraintes et directive go](ci-cd/github/renovate-gomod.md)

### GitLab

- [Optimiser sa CI GitLab](ci-cd/gitlab/ci/optimize.md)
- [Intégrer un scan d'image à sa CI](ci-cd/gitlab/ci/scan_image.md)
- [GitLab Runner sur GKE Spot : cold start, tags, ephemeral storage et migration](ci-cd/gitlab/runners_kubernetes.md)
- [Utilisation de la CLI officielle](ci-cd/gitlab/cli.md)

### Git hooks

- [Lefthook : migrer de pre-commit, config partagée, remote épinglé et CI](ci-cd/hooks/lefthook.md)
- [prek : migrer de pre-commit, gain mesuré et CI vérifiée](ci-cd/hooks/prek.md)

## Containers

### Docker

- [Utiliser un proxy pour pull les images Docker](containers/docker/use_proxy.md)
- [Templates docker-compose](containers/docker/compose/templates.md)

### Kafka

- [Kafkactl, un outil magique](containers/kafka/kafkactl.md)

## Web & hébergement

### nginx & PHP

- [Configurer nginx pour utiliser IPv6](web/nginx/ipv6_nginx.md)
- [Forcer le SSL sous nginx](web/nginx/nginx_ssl.md)
- [Installer son Serveur Web : nginx, PHP-FPM et MariaDB](web/nginx/installation.md)
- [Installer une version custom de PHP](web/nginx/php_custom_version.md)
- [PHP avec Sury sur Debian : EXPKEYSIG, pinning et patch de CVE avec Ansible](web/php/sury.md)
- [Être encore plus safe en customisant son header Server nginx](web/nginx/custom_server_header.md)
- [Obtenir les bonnes IP sur apache derrière un reverse proxy](web/nginx/fetch_good_ips.md)

### HAProxy

- [Reverse proxy: HAProxy](web/haproxy/overview.md)
- [HAProxy : exploitation au quotidien](web/haproxy/operations.md)
- [HAProxy : Comportement d'une limite mémoire](web/haproxy/memory_limit.md)
- [HAProxy : Performance tuning](web/haproxy/performance_tuning.md)
- [Logs HAProxy dans Fluent Bit : parsing IPv4 et IPv6, métriques et alertes](web/haproxy/logs_fluentbit.md)

### Varnish

- [Config varnish](web/varnish/config.md)

### Mail

- [Postfix/Dovecot/DKIM/Postgrey et plus encore](web/mail.md)
- [Configurer DKIM avec Exim](web/mail/exim_manage_dkim.md)

### DNS & FTP

- [Installer son serveur FTP](web/ftp.md)
- [Installer son NS ainsi que son resolveur DNS via BIND9](web/dns.md)

### WordPress

- [Requêtes SQL pour migrer son WordPress](web/wordpress/migrate_wordpress_sql.md)
- [Requêtes SQL afin d'optimiser son site](web/wordpress/tips_sql.md)

### Benchmark

- [Benchmark avec une random query string](web/benchmark/benchmark_random_querystring.md)

### Troubleshooting

- [Troubleshooting TLS : MOZILLA_PKIX_ERROR](web/troubleshooting.md)

## Networking

### Général

- [Tester la bande passante effective de son serveur avec des proofs files](networking/proof_files.md)
- [Les weathermaps](networking/weathermap.md)
- [Lister les préfixes annoncés par un AS](networking/list_prefix_asn.md)

### Cisco

- [Commandes de base Cisco IOS](networking/cisco/commandes_base.md)
- [Cisco : Créér son VLAN](networking/cisco/vlan.md)
- [QoS Cisco](networking/cisco/qos.md)
- [no ip domain-lookup : désactiver la résolution DNS sur Cisco IOS](networking/cisco/dns.md)
- [STP : Spanning Tree Protocol](networking/cisco/stp.md)
- [Serveur SSH](networking/cisco/ssh.md)
- [Installer un serveur DHCP sur un routeur Cisco](networking/cisco/serveur_dhcp.md)
- [Switch Cisco : Accroître la sécurité](networking/cisco/security.md)
- [Cisco : Routage Inter-VLAN](networking/cisco/routage_vlan.md)
- [Le Protocole CDP](networking/cisco/cdp.md)
- [Le Protocole LLDP](networking/cisco/lldp.md)
- [Désactiver la propagation du TTL en MPLS](networking/cisco/mpls/ttl_propagation.md)
- [OSPF en IPv6](networking/cisco/ipv6/ospf_ipv6.md)
- [Autoriser les transceiver no-name](networking/cisco/transceiver/noname.md)

### pfSense

- [Mise à jour de la bogon list via l'interface graphique](networking/pfsense/update_bogon_list.md)
- [Ajouter une gateway en dehors de son réseau](networking/pfsense/network/gateway_outside_network.md)

## Hypervisors

### Proxmox

- [Ajouter une ISO depuis une URL](hypervisor/proxmox/insert_iso_from_url.md)
- [Résoudre l'erreur « VM is locked »](hypervisor/proxmox/troubleshooting/vm_locked.md)
- [NAT pour les VMs Proxmox](hypervisor/proxmox/networking/nat.md)
- [Gérer son cluster Proxmox](hypervisor/proxmox/cluster.md)
- [Créer sa VM en CLI avec cloud-init](hypervisor/proxmox/vm_as_cli.md)
- [Avoir un Proxmox clean](hypervisor/proxmox/bootstrap_pve.md)

### ESXi

- [Accéder à la console de l'ESXi](hypervisor/esxi/misc/shell_access.md)
- [ESXi : commandes réseau en vrac](hypervisor/esxi/commands/network.md)
- [Uploader ses ISO en ligne de commande](hypervisor/esxi/upload_iso_cli.md)

## Services auto-hébergés

### Applications

- [selfoss, son Reader RSS self-hosted](selfhost/selfoss.md)
- [Nextcloud, son cloud personnel](selfhost/nextcloud.md)
- [Sonerezh](selfhost/sonerezh.md)
- [yt-dlp : télécharger et archiver ses vidéos en CLI](selfhost/youtubedl.md)
- [Gérer son serveur en ligne via Ajenti](selfhost/ajenti.md)
- [Streamer sa musique depuis Koel](selfhost/koel.md)
- [Partager ses fichiers avec H5ai](selfhost/h5ai.md)
- [Guacamole : l'outil idéal pour établir des sessions RDP, SSH et VNC](selfhost/guacamole.md)

### Torrent

- [ruTorrent, WebUI rTorrent](selfhost/torrent/rutorrent.md)
- [Créer ses torrents avec mktorrent](selfhost/torrent/mktorrent.md)

## Systèmes & desktop

### macOS

- [Brew, le package manager de macOS](os/mac/brew.md)
- [Brew : L'installer sans Xcode](os/mac/brew_xcode.md)
- [Enlever le premier caractère bizarre de iTerm](os/mac/iterm/troubleshooting/first_chat.md)
- [Remap le Alt+Arrow de iTerm](os/mac/iterm/troubleshooting/alt_arrow.md)

### Windows Server

- [Setup de base d'un Windows 2012R2](os/windows/server/powershell/first_setup.md)
- [Installer et configurer un serveur DHCP en PowerShell](os/windows/server/powershell/dhcp_server.md)
- [Manipuler les HDD en PowerShell](os/windows/server/powershell/storage/pool.md)
- [Autoriser l'ICMP sur un serveur Windows 2012R2 en PowerShell](os/windows/server/powershell/allow_icmp.md)
- [Importer des utilisateurs CSV dans un AD via PowerShell](os/windows/server/powershell/import_csv_users.md)
- [Windows : clés de registre utiles](os/windows/server/registry/useful_keys.md)
- [Exécuter un script PowerShell via une tâche planifiée](os/windows/server/admin/jobs/schedule_jobs_scripts.md)
- [Désactiver TLSv1 et TLSv1.1](os/windows/server/powershell/disable_tlsv1.md)
- [Connaitre le temps d'exécution d'une commande PowerShell](os/windows/server/powershell/command_time_execution.md)
- [Accéder au Firewall sans Icône ni raccourci](os/windows/server/firewall/access_without_shortcut.md)
- [PowerShell : variables built-in utiles](os/windows/server/powershell/useful_vars.md)
- [Initier des connexions iSCSI en CLI](os/windows/server/powershell/initiate_iscsi.md)
- [Installer des drivers via PowerShell](os/windows/server/powershell/install_drivers.md)
- [Définir PowerShell en temps que shell par défaut](os/windows/server/core/setup_default_powershell.md)

### Windows Desktop

- [Ameliorer sa privacy sous Windows](os/windows/desktop/tips/improve_privacy.md)
- [Hosts File](os/windows/desktop/tips/hosts_file.md)
- [Installer tous les logiciels de base via un simple installateur](os/windows/desktop/tips/install_main_softwares.md)

### IDE

- [Sublime Text : Le codage Efficace](os/misc/st3.md)

## Hardware

### Serveurs HP

- [Commandes HP Smart Array en CLI (Utilisable pour un ESX...)](hardware/server/hp/cli_sas.md)
- [Lancer la console iLO depuis un Mac](hardware/server/hp/run_ilo.md)
- [Lancer une ancienne console iLO](hardware/server/hp/run_old_ilo.md)

### Cartes réseau

- [Identifier and upgrade son firmware Mellanox](hardware/nic/mellanox/identify_and_upgrade_firmware.md)

### Disques & SAN

- [Repérer un disque dur défaillant en le faisant clignoter](hardware/san/netapp/blink_led_hdd.md)
- [WD Green HDD, Comment prémunir le old_age prématuré](hardware/hdd/wd/fix_hdd.md)

## Divers

- [Mes sources](misc/sources.md)
- [Liens en vrac](misc/useful_links.md)
- [Performances Linux](misc/linux_performances.md)
- [Optimisations Linux : liens de référence](misc/optimization.md)
- [Créer un pull request template et des issue templates sur GitHub](misc/github_template.md)
- [Informations utile sur les dénominations fibre optique](misc/fibre_optique/info_transceiver.md)
- [Télécharger les sous-titres Netflix simplement](misc/download/netflix_subs.md)
