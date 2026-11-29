---
article: docs/selfhost/guacamole.md
checked: '2026-11-29'
commit: ba255aa1c3b59deecbe19cea792b53958ad945c5
sources: []
unpinned: 7
---

# docs/selfhost/guacamole.md

Version courante au 2026-11-29 : 1.6.0 (dernier tag des 2 clones, `downloads.apache.org/guacamole/` ne liste rien au-dessus). Pas de release postérieure à l'article.

| Severity | Line | Article | Actual |
|---|---|---|---|
| IMPRECISE | docs/selfhost/guacamole.md:122 | "FreeRDP 3, dont le support est encore marqué expérimental par Guacamole (RemoteApp notamment)" | Source missing : ni le code ni les release notes 1.6.0 ne disent "expérimental". Les notes listent seulement "Add support for FreeRDP 3.0.0" (GUACAMOLE-1026) et des bugs RemoteApp ("Connecting to unpublished RemoteApp results in black screen", <https://guacamole.apache.org/releases/1.6.0/>). Non validé, à sourcer ou reformuler. |
| IMPRECISE | docs/selfhost/guacamole.md:113 | "`security` (`nla` dans la majorité des cas)" | Le défaut est la négociation : `src/protocols/rdp/settings.c:294 @ 1.6.0` "By default, the security mode is negotiated ("any")." Le champ n'est donc pas obligatoire, `nla` est un choix et non un prérequis. |
| IMPRECISE | docs/selfhost/guacamole.md:113 | "faute de quoi la connexion échoue sans message explicite" | Source missing : comportement de `ignore-cert` non vérifié en exécution (`settings.c:769` ne fait que lire le booléen). |
| IMPRECISE | docs/selfhost/guacamole.md:34 | "guacd ... écoute sur le port 4822 en local" | Vrai pour guacd compilé : `src/guacd/conf.h:29` `#define GUACD_DEFAULT_BIND_HOST "localhost"`, port `"4822"`. Dans le compose, guacd est joint par le réseau Docker depuis le conteneur guacamole, donc pas en boucle locale du conteneur webapp. Wording à nuancer. |
| IMPRECISE | docs/selfhost/guacamole.md:196 | Teleport : "RBAC, certificats courts et audit centralisé" | Source missing, hors périmètre Guacamole, non vérifié. |

Claims vérifiés et confirmés (sans écart) : guacadmin/guacadmin (`002-create-admin-user.sql:20 @ 1.6.0`, "Create default user "guacadmin" with password "guacadmin""), `initdb.sh --postgresql` (`guacamole-docker/bin/initdb.sh`), noms des variables `POSTGRESQL_*` / `GUACD_HOSTNAME` (README docker), recording RDP/VNC/SSH/telnet + typescript SSH/telnet (`recording-path`, `typescript-path` dans les 4 `settings.c`), token en `localStorage` (`authenticationService.js:92` `GUAC_AUTH_TOKEN`), repli HTTP des websockets (`Tunnel.js` ChainedTunnel), `enable-drive`/`drive-path`/`ignore-cert`/`security` (`rdp/settings.c:70-80`), webapp 1.6.0 en `javax.servlet` (`CacheRevalidationFilter.java`), ordre `~/.guacamole` puis `/etc/guacamole` (`LocalEnvironment.java:180-185`), chargement automatique de `user-mapping.xml` (`FileAuthenticationProvider.java:71,89`), URLs closer.cgi et `.war.sha256` en 200 et `sha256sum -c` compatible (fichier : `b41ceb1e...  guacamole-1.6.0.war`).

## Tests

- Conteneur `debian:13` (arm64) : `apt install` de la liste exacte du bloc (ligne 129-133) : OK. Candidats : freerdp3-dev 3.15.0+dfsg-2.1+deb13u3, tomcat10 10.1.60-1~deb13u1, tomcat9 absent (confirme "pas de Tomcat 9"), `javax2jakarta` présent via tomcat-jakartaee-migration 1.0.9, utilisateur `tomcat` existant (le `chown tomcat` est valide).
- `./configure --with-systemd-dir=/etc/systemd/system` sans flag, puis `make` : ECHEC, `error: 'codecs_free' is deprecated: [since 3.6.0] ... [-Werror=deprecated-declarations]`. Confirme l'affirmation "-Werror + fonctions dépréciées de FreeRDP 3.15".
- Même configure avec `CFLAGS="-O2 -Wno-error=deprecated-declarations"` : build OK, FreeRDP3 détecté, `make install` OK, `guacd.service` installé dans `/etc/systemd/system`, plugins RDP (`libguac-common-svc-client.so`, `libguacai-client.so`) dans `/usr/lib/aarch64-linux-gnu/freerdp3` (confirme l'absence de lien symbolique). Non exécutés : conversion javax2jakarta du .war, démarrage Tomcat/guacd, compose (pas de test de bout en bout), nginx.
- Blocs yaml/json non revérifiés (hook check-code-blocks).

Tally: claims=33 ERROR=0 OUTDATED=0 IMPRECISE=5
