---
article: docs/databases/mysql/troubleshooting/replication_slave.md
checked: '2026-11-29'
commit: f954ef40ccf32815bedc8fc67e78a08c35d52eda
sources:
- repo: mysql-mysql-server
  path: sql/rpl_replica.cc
  lines: 9549-9567, 10225-10236, 10466-10482, 10675-10690, 10747-10760, 10806-10830
  ref: origin/8.4
  commit: 14f6f5119f993f74a8514352108d9337182d5be5
- repo: mysql-mysql-server
  path: share/messages_to_clients.txt
  lines: 4543, 6186-6187, 6770-6771, 6849-6850
  ref: origin/8.4
  commit: 14f6f5119f993f74a8514352108d9337182d5be5
- repo: mysql-mysql-server
  path: share/messages_to_error_log.txt
  lines: '9403'
  ref: origin/8.4
  commit: 14f6f5119f993f74a8514352108d9337182d5be5
- repo: mysql-mysql-server
  path: sql/sql_yacc.yy
  lines: 13632, 13809, 13816
  ref: origin/8.4
  commit: 14f6f5119f993f74a8514352108d9337182d5be5
- repo: mysql-mysql-server
  path: sql/sys_vars.cc
  lines: 2157-2164, 4058-4059, 6204-6211
  ref: origin/8.4
  commit: 14f6f5119f993f74a8514352108d9337182d5be5
- repo: mysql-mysql-server
  path: client/mysqldump.cc
  lines: 492-509, 786, 5413-5427
  ref: origin/8.4
  commit: 14f6f5119f993f74a8514352108d9337182d5be5
unpinned: 5
---

# docs/databases/mysql/troubleshooting/replication_slave.md

Article daté du 2026-02-21 (premier commit). Les commandes `REPLICA`/`SOURCE`, la purge des relay logs par `CHANGE REPLICATION SOURCE TO`, le refus de `SOURCE_AUTO_POSITION=1` avec fichier/position, `SHOW BINARY LOG STATUS`, `mysqldump --source-data=2`, la disparition des anciens mots-clés en 8.4 et les versions 8.0.22/8.0.23 sont confirmés dans le source et par un run sur `mysql:8.4`.

| Severity | Line | Article | Actual |
|---|---|---|---|
| IMPRECISE | docs/databases/mysql/troubleshooting/replication_slave.md:49 et :64 | "`Relay_Source_Log_File` / `Exec_Source_Log_Pos` : la dernière transaction **exécutée** ... C'est le point de reprise" puis `CHANGE REPLICATION SOURCE TO SOURCE_LOG_FILE=..., SOURCE_LOG_POS=...` | Vrai seulement sans trou MTA. En 8.4, `replica_parallel_workers` vaut 4 par défaut (`DEFAULT(4)`, `sql/sys_vars.cc:6209 @ origin/8.4`) et `replica_preserve_commit_order` est `DEFAULT(true)` (`sql/sys_vars.cc:4059`), ce qui évite les trous. Avec `replica_preserve_commit_order=OFF` (ou un réplica arrêté sur erreur en mode MTA avec trous), `Exec_Source_Log_Pos` n'est plus un point de reprise sûr et la commande est refusée : `sql/rpl_replica.cc:10476-10480 @ origin/8.4` ("Change-Master can't be done if there is a mts group gap. That requires mts-recovery which START REPLICA provides.") ; message `share/messages_to_clients.txt:6850` : "CHANGE REPLICATION SOURCE cannot be executed when the replica was stopped with an error or killed in MTA mode. Consider using RESET REPLICA or START REPLICA UNTIL." Condition non dite dans l'article. |
| IMPRECISE | docs/databases/mysql/troubleshooting/replication_slave.md:82 | "`Access denied` ou `error connecting to source`" | Le message réel est en majuscule initiale et sans cette forme : `share/messages_to_clients.txt:4543 @ origin/8.4` : "Error connecting to source: %-.128s". Un `grep` sensible à la casse sur le texte de l'article ne le trouverait pas. `Access denied` est le texte MySQL du serveur, inclus dans ce message (non vérifié en run, pas de primaire de test). |
| IMPRECISE | docs/databases/mysql/troubleshooting/replication_slave.md:76 | "`Replica_IO_Running: No` vient le plus souvent d'un problème de connexion ou d'auth ... ou d'un binlog purgé" | "Le plus souvent" : source missing, aucune statistique dans le code ni dans la doc amont. Non validé, formulation d'opinion. |
| IMPRECISE | docs/databases/mysql/troubleshooting/replication_slave.md:22 | "`SHOW REPLICA STATUS`, `STOP REPLICA` et `START REPLICA` passent depuis la 10.5.1" (MariaDB) | Les mots-clés `REPLICA`/`REPLICAS` existent bien dans MariaDB (`sql/lex.h:540-541 @ origin/main` : le mot-clé REPLICA mappé sur l'ancien symbole) et `CHANGE MASTER` reste la forme officielle (`sql/sql_yacc.yy:2371` : `CHANGE MASTER_SYM optional_connection_name TO_SYM`). Le numéro exact 10.5.1 n'a pas pu être confirmé (clone `--filter=blob:none` trop lent pour `git tag --contains`) : source missing sur ce point. |

## Claims vérifiées sans écart

- Les 3 anciennes commandes citées ligne 22 de l'article sont en erreur de syntaxe sur 8.4 (run : `ERROR 1064`). `sql/sql_yacc.yy:13816 @ origin/8.4` ne connaît que `SHOW REPLICA_SYM STATUS_SYM` et `:13809` `SHOW BINARY_SYM LOG_SYM STATUS_SYM`.
- Syntaxe `REPLICA` à partir de 8.0.22 et `CHANGE REPLICATION SOURCE TO` à partir de 8.0.23 : absent dans le grammaire de `mysql-8.0.22`, présent dans `mysql-8.0.23`.
- Erreur 1594 "Relay log read failure: Could not parse relay log event entry." : message `Relay log read failure: %s` (`share/messages_to_clients.txt:6187`), texte "Could not parse relay log event entry" présent dans les tests amont (`mysql-test/suite/group_replication/include/gr_recovery_donor_failover.inc:36`).
- Purge des relay logs quand les 2 threads sont arrêtés et sans `RELAY_LOG_FILE`/`RELAY_LOG_POS` : `sql/rpl_replica.cc:9565-9567` et `:10683-10685`.
- `SOURCE_AUTO_POSITION=1` avec `SOURCE_LOG_FILE` refusé : `share/messages_to_clients.txt:6771` : "Parameters SOURCE_LOG_FILE, SOURCE_LOG_POS, RELAY_LOG_FILE and RELAY_LOG_POS cannot be set when SOURCE_AUTO_POSITION is active."
- Erreur 1236 : `share/messages_to_error_log.txt:9403` : "Got fatal error %d from source when reading data from binary log: '%-.512s'".
- `binlog_expire_logs_seconds` existe (défaut 2592000, `sql/sys_vars.cc:2162`).
- `mysqldump --single-transaction --source-data=2 --all-databases` écrit en commentaire `-- CHANGE REPLICATION SOURCE TO SOURCE_LOG_FILE='binlog.000002', SOURCE_LOG_POS=158;` (run) ; `grep -m1` le trouve.
- `SHOW BINARY LOG STATUS` valide en 8.4 (run).

## Tests

- `docker run mysql:8.4` : les 3 anciennes commandes de la ligne 22 donnent `ERROR 1064`; `SHOW BINARY LOG STATUS` OK; `SHOW REPLICA STATUS` OK (vide); `SELECT @@replica_parallel_workers, @@binlog_expire_logs_seconds` donne `4` et `2592000`; `mysqldump --single-transaction --source-data=2 --all-databases | grep -m1 'CHANGE REPLICATION SOURCE TO'` trouve la ligne commentée. Log : `/private/tmp/claude-503/-Users-jeremy-Documents-perso-git-pixibixi-github-io/e8c9ab85-17fa-4b17-b560-c53b7b061d6d/scratchpad/work/replication_slave/run.log`.
- `CHANGE REPLICATION SOURCE TO SOURCE_AUTO_POSITION=1, SOURCE_LOG_FILE=..., SOURCE_LOG_POS=4` sur un serveur sans GTID : `ERROR 1777` (GTID_MODE = OFF), donc le refus fichier/position n'a été vérifié que dans le source, pas en run.
- Non testé : une réplication réelle primaire/réplica (relay log corrompu, 1236, Access denied) : pas d'environnement à 2 nœuds monté.
- Freshness : tags 8.4 / 9.7 vus (`origin/9.7` existe), pas de changement de ces commandes repéré dans le code lu.

Tally: claims=16 ERROR=0 OUTDATED=0 IMPRECISE=4
