---
article: docs/linux/security/password_pam.md
checked: '2026-11-29'
commit: fefb65ccea9181cf5db9aca5a422996df6aeae1f
sources: []
unpinned: 3
---

# docs/linux/security/password_pam.md

Article daté du 2026-11-04 (dernier commit de réécriture). 22 claims extraites et vérifiées. Une seule imprécision mineure, tout le reste tient (source + exécution en conteneur).

| Severity | Line | Article | Actual |
|---|---|---|---|
| IMPRECISE | docs/linux/security/password_pam.md:88 | "Ces valeurs ne sont lues qu'à la création du compte (`useradd`)" | Le man dit la même chose, mais le code lit aussi `PASS_MAX_DAYS` et `PASS_WARN_AGE` dans `newusers`, `pwconv`, `chpasswd` et `usermod` quand ils créent une entrée shadow manquante (`src/chpasswd.c:517-518`, `src/usermod.c:1717-1718`, `src/newusers.c:581-582`). Le lecteur fait la bonne chose (les comptes existants ne bougent pas), seul le "(`useradd`)" est restrictif. Man: "`PASS_MAX_DAYS`, and `PASS_WARN_AGE` are only used at the time of account creation. Any changes to these settings won't affect existing accounts." (`man/login.defs.5.xml:216-221 @ origin/master`) |

## Claims vérifiées sans écart

- L18 `pam_cracklib` retiré de Linux-PAM en 1.5.0: commit `d702ff7 Remove deprecated pam_cracklib module`, `git tag --contains` donne `v1.5.0` en premier.
- L18 `libpam-cracklib` absent depuis Debian 12: `apt-cache policy` sur debian:11 donne le candidat `1.4.0-9+deb11u2`, debian:12 / debian:13 / ubuntu:24.04 aucun candidat.
- L22-L31 `libpwquality-tools` apporte `pwscore`; `pam-auth-update` ajoute `password requisite pam_pwquality.so retry=3` dans `common-password` (debian:12/13 et ubuntu:24.04, `/usr/share/pam-configs/pwquality`).
- L36 fichiers `pwquality.conf` et `pwquality.conf.d/`, `pam-auth-update` n'y touche pas: man `pwquality.conf.5.pod`, `/etc/security/pwquality.conf.d/*.conf` lus en ordre ASCII.
- L40 `minlen` défaut 8, plancher 6: `PWQ_DEFAULT_MIN_LENGTH 8`, `PWQ_BASE_MIN_LENGTH 6` (`src/pwqprivate.h:48,72`), "Cannot be set to lower value than 6. (default 8)".
- L41 `difok` défaut 1: "(default 1)".
- L42 `dcredit`/`ucredit`/`lcredit`/`ocredit`, L43 `minclass` (4 classes): man.
- L44 `retry` défaut 1, "Prompt user at most N times before returning with error. The default is 1." Exécuté: `retry = 3` dans `pwquality.conf` donne 3 refus puis "Have exhausted maximum number of retries".
- L45 `enforce_for_root`: "This option is off by default which means that just the message about the failed check is printed but root can change the password anyway." Clé reconnue dans `pwquality.conf` (`settings.c:96`, type SET).
- L47 credits positifs = bonus plafonné, négatifs = minimum, défaut 0: `src/check.c:278-320`. Confirmé par exécution (voir Tests).
- L49-L60 exemple de conf: `Azerty123` refusé (pas de caractère spécial), `Qwxzkjhgfd1!` refusé ("less than 3 digits"), `Qwxzkjhg12!3Z` accepté (score 36).
- L62-L66 `pwscore` lit stdin et répond un score ou la raison du refus (`src/pwscore.c:57-85`).
- L70 `pam_pwhistory` livré avec Linux-PAM, stocke dans `/etc/security/opasswd`: `pam_pwhistory.8.xml:152,250`.
- L72-L76 ordre pwquality, pwhistory, pam_unix, options `remember=5 use_authtok enforce_for_root` et ligne `pam_unix` `[success=1 default=ignore] ... obscure use_authtok try_first_pass yescrypt`: textuellement identique au `common-password` debian:13 / ubuntu:24.04. Test fonctionnel: réutiliser l'ancien mot de passe donne "Password has been already used. Choose another.", `/etc/security/opasswd` créé.
- L78 modification locale: "pam-auth-update: Local modifications to /etc/pam.d/common-*, not updating." puis "Run pam-auth-update --force to override."; `--force` réécrit le fichier et supprime la ligne pwhistory.
- L84-L86 définitions `PASS_MAX_DAYS`, `PASS_MIN_DAYS`, `PASS_WARN_AGE`: man login.defs.
- L88 `PASS_MIN_DAYS` plus lu depuis shadow 4.20: commit `52f69b78 login.defs(5): PASS_MIN_DAYS: Remove configuration variable`, contenu dans `4.20.0-rc3` puis `4.20.0` (`useradd.c`: `spent->sp_min = -1;`). Debian 13 en 4.17: `passwd 1:4.17.4-2`. `PASS_MIN_DAYS 0` présent dans le `login.defs` Debian 13, donc encore lu.
- L94-L96 `chage -M 90 -m 1 -W 14` puis `chage -l`: exécuté sur debian:12 et 13, sortie "Minimum ... 1 / Maximum ... 90 / warning ... 14".

## Tests

- debian:13 (conteneur jetable): install `libpam-pwquality libpwquality-tools`, lecture de `common-password` et `/usr/share/pam-configs/pwquality`, `pwscore` avec conf par défaut (`Azerty123` refusé dictionnaire, `abc` "shorter than 8 characters") puis avec la conf de l'article (refus et accepts conformes aux credits).
- debian:13: insertion de la ligne `pam_pwhistory` de l'article, `pam-auth-update --package` (refus local modif) puis `--force` (écrase), test `passwd` réel avec réutilisation d'un ancien mot de passe (refusé par pwhistory), `/etc/security/opasswd` créé.
- debian:13: `retry = 3` dans `pwquality.conf`, 3 essais de `passwd` puis abandon.
- debian:11/12/13 et ubuntu:24.04: `apt-cache policy libpam-cracklib`; ubuntu:24.04: `common-password` après install de `libpam-pwquality` identique à Debian.
- debian:12/13: `chage -M 90 -m 1 -W 14 u && chage -l u`.
- Fraîcheur: libpwquality, Linux-PAM (v1.7.3 en tête) et shadow (4.20.4 en tête) relus sur origin/master après fetch, rien depuis la réécriture ne touche une claim.
- Les fences `yaml`/`json` ne sont pas concernées (aucune).

Tally: claims=22 ERROR=0 OUTDATED=0 IMPRECISE=1
