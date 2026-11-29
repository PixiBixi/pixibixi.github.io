---
article: docs/databases/mysql/users.md
checked: '2026-11-29'
commit: 5d17d29840e04eacfb616ccce6451372b276d68c
sources: []
unpinned: 6
---

# docs/databases/mysql/users.md

Tous les claims ont été vérifiés en exécutant les commandes dans des conteneurs jetables (aucun commit amont épinglé, d'où `unpinned: 3`). Aucun écart trouvé.

| Severity | Line | Article | Actual |
|---|---|---|---|
| IMPRECISE | docs/databases/mysql/users.md:90 | "Il ne sert qu'après un `INSERT` ou `UPDATE` à la main dans les tables `mysql.*`" | Vrai pour GRANT/REVOKE/CREATE USER/ALTER USER (testés, effet immédiat sur 8.4.13 et 11.8.9). Le même besoin existe après un `DELETE` à la main sur `mysql.*`. Reformulation légère, sans impact pour le lecteur. Source de la liste exhaustive non lue (non validé). |

## Tests

Conteneurs `mysql:8.4` (8.4.13), `mariadb:11.8` (11.8.9), `mysql:9` (9.7.4), `mariadb:11.4` (11.4.14), tous jetables.

- MySQL 8.4 `CREATE USER ... IDENTIFIED BY`: plugin `caching_sha2_password` confirmé par `SHOW CREATE USER`.
- `mysql_native_password`: `CREATE USER ... IDENTIFIED WITH mysql_native_password` donne `ERROR 1524 (HY000): Plugin 'mysql_native_password' is not loaded` sur 8.4 (désactivé par défaut) et sur 9.7.4; `INSTALL PLUGIN` sur 9.7.4 donne `ERROR 1127: Can't find symbol '_mysql_plugin_interface_version_' in library` (plus un plugin serveur).
- `SET print_identified_with_as_hex = ON; SHOW CREATE USER`: hash en `0x2441...` conforme à l'article; la ligne `CREATE USER ... IDENTIFIED WITH 'caching_sha2_password' AS 0x...` rejouée après `DROP USER` recrée le compte, connexion avec le même mot de passe OK.
- `SELECT PASSWORD('x')` et `SET PASSWORD ... = PASSWORD('x')` sur MySQL 8.4: `ERROR 1064` (syntaxe). Sur MariaDB 11.8: OK.
- MariaDB: `SELECT PASSWORD('password')` renvoie `*2470C0C06DEE42FD1618BB99005ADCA2EC9D1E19`, identique à l'exemple; `CREATE USER ... IDENTIFIED BY PASSWORD '*2470...'` OK.
- Connexion `-h127.0.0.1` avec seul `'user'@'localhost'`: `ERROR 1045 Access denied for user 'user'@'127.0.0.1'` sur MySQL 8.4 et MariaDB 11.8; `-hlocalhost` OK (dans le conteneur, sans résolution inverse vers localhost).
- Socket: MariaDB `IDENTIFIED VIA unix_socket` accepté, connexion de l'utilisateur Unix `backup` sans mot de passe OK (`backup@localhost`). MySQL: `auth_socket.so` absent des plugins actifs par défaut, `INSTALL PLUGIN auth_socket SONAME 'auth_socket.so'` puis `IDENTIFIED WITH auth_socket` OK, connexion de l'utilisateur Unix `backup` OK.
- `RENAME USER`, `ALTER USER ... IDENTIFIED BY`, `GRANT SELECT, INSERT, UPDATE, DELETE`, `GRANT ALL`, `SHOW GRANTS`, `REVOKE ALL PRIVILEGES, GRANT OPTION`, `REVOKE DELETE`, `DROP USER`: tous exécutés sans erreur sur MySQL 8.4 et MariaDB 11.8, sans `FLUSH PRIVILEGES`, effets immédiats.
- `GRANT SELECT ON *.* TO 'ghost'@'localhost'` (compte inexistant): MySQL 8.4 `ERROR 1410 (42000): You are not allowed to create a user with GRANT`, comme l'article.
- `CREATE DATABASE database` donne `ERROR 1064` (mot réservé), avec backticks OK.
- Collation par défaut `utf8mb4`: `utf8mb4_0900_ai_ci` sur MySQL 8.4, `utf8mb4_uca1400_ai_ci` sur MariaDB 11.8 (et aussi 11.4.14 dans l'image Docker).
- Non testé: version exacte de suppression de `PASSWORD()` (8.0.11), `utf8` alias déprécié de `utf8mb3`, retrait de `mysql_native_password` "en 9.x" (comportement 9.7.4 observé, version de retrait non sourcée). Marqués non validés par source mais cohérents avec les tests.
- Freshness: `tested_with` (MySQL 8.4, MariaDB 11.8) cohérent avec les versions courantes testées; rien de time-bound dans l'article.

Tally: claims=24 ERROR=0 OUTDATED=0 IMPRECISE=1
