---
article: docs/linux/security/hardening_sshd.md
checked: '2026-11-29'
commit: 8ea8baa899407b45ecb3a52a45d18e8a0ffb1c71
sources: []
unpinned: 2
---

# docs/linux/security/hardening_sshd.md

L'article est globalement exact : 41 claims vérifiés contre le source OpenSSH et un sshd 10.0 réel (Debian trixie), 0 ERROR, 0 OUTDATED, 2 IMPRECISE.

| Severity | Line | Article | Actual |
|---|---|---|---|
| IMPRECISE | docs/linux/security/hardening_sshd.md:73 | "Ici, une session interactive sans trafic pendant 15 minutes est fermée" avec `ChannelTimeout session=15m` | Le type `session` couvre aussi l'exécution de commandes, scp et sftp, pas seulement le shell interactif : une commande longue sans sortie (backup, rsync muet) ou un transfert sans trafic sera aussi coupé. `sshd_config.5 @ origin/master`: "The interactive main session, including shell session, command execution, .Xr scp 1 , .Xr sftp 1 , etc." |
| IMPRECISE | docs/linux/security/hardening_sshd.md:59 | "La version d'OpenSSH (`OpenSSH_10.0p1`) reste annoncée" | Debian 13 livre `10.0p2`, pas `10.0p1`. Sortie réelle dans debian:trixie : `OpenSSH_10.0p2 Debian-7+deb13u4, OpenSSL 3.5.7 9 Jun 2026` (`ssh -V`). Le fond (version non masquable) reste vrai. |

## Claims vérifiés sans écart

- `Include /etc/ssh/sshd_config.d/*.conf` en tête du `sshd_config` Debian (ligne 12, avant toute directive) : `grep -n Include` dans trixie.
- `AuthenticationMethods publickey`, `PasswordAuthentication no`, `KbdInteractiveAuthentication no` : `sshd -t` rc=0, `sshd -T` les reflète.
- `ChallengeResponseAuthentication` alias déprécié : `sshd_config.5 @ origin/master:1037-1038` "ChallengeResponseAuthentication is a deprecated alias for this." Accepté par `sshd -t`.
- `PermitRootLogin` défaut `prohibit-password` depuis 7.0 : `servconf.c @ V_6_9_P1:225` `PERMIT_YES`, `@ V_7_0_P1:227` `PERMIT_NO_PASSWD`; `sshd_config.5`: "The default is prohibit-password."
- `DebianBanner no` : accepté et reflété par `sshd -T` sur Debian (patch Debian, absent d'upstream).
- `LoginGraceTime` défaut 120s : `sshd_config.5:1186` "The default is 120 seconds."
- `ClientAliveCountMax 0` désactive la coupure depuis 8.2 : phrase "Setting a zero ClientAliveCountMax disables connection termination." absente de `sshd_config.5 @ V_8_1_P1`, présente `@ V_8_2_P1:522`.
- `ChannelTimeout` depuis 9.2 : option absente de `servconf.c @ V_9_1_P1`, présente `@ V_9_2_P1`.
- `PerSourcePenalties` actif par défaut depuis 9.8 : absent `@ V_9_7_P1`, `servconf.c @ V_9_8_P1:425` `per_source_penalty.enabled = 1`; `sshd -T` sur 10.0 affiche `persourcepenalties crash:90 authfail:5 noauth:1 ...`.
- KEX par défaut post-quantique : `mlkem768x25519-sha256` en tête depuis 10.0 (`myproposal.h @ V_10_0_P1:28`), `sntrup761x25519-sha512` en tête en 9.9 (`@ V_9_9_P1:28`); confirmé par `sshd -T` sur 10.0.
- `UsePrivilegeSeparation` : `sDeprecated` en 7.5 et 10.3 (`servconf.c @ V_10_3_P1:714`), absent de la table `@ V_10_4_P1` (donc `Bad configuration option`, `servconf.c:597`). Test 10.0 : "Deprecated option UsePrivilegeSeparation", rc=0.
- `LogLevel VERBOSE`, `PermitUserEnvironment no` défaut `no` : `sshd_config.5` "The default is no."; `sshd -T` OK.
- `Subsystem sftp internal-sftp -f AUTHPRIV -l INFO` : `sshd -t` rc=0.
- `AllowUsers user@host` valide; `AllowGroups` sans forme `user@host` : `auth.c:202-210` `ga_match(options.allow_groups, ...)` sur noms de groupe seuls.
- `Match Address *,!1.2.3.4,!10.20.30.40` / `DenyGroups admin` : `sshd -T -C user=admin,host=bastion,addr=1.2.3.4` ne renvoie pas denygroups, `addr=9.9.9.9` renvoie `denygroups admin`. Un `Match` dans un fichier inclus ne déborde pas sur la suite (`servconf.c` Include : `*activep = oactive;`).
- `ssh -Q cipher|cipher-auth|mac|kex|key` : 10, 3, 16, 15, 14 entrées sur 10.0.
- `no-pty` ne bloque pas les commandes, `restrict`, `command=`, `from=` : `sshd.8 @ origin/master` (entrées `command=`, `no-pty`); comportement standard.
- `ssh-keygen -t ed25519-sk -O verify-required` : option acceptée (la génération attend l'authenticator).
- SSHFP : `ssh-keygen -r <host>` sans `-f` lit les clés d'hôte locales (`ssh-keygen.c:3946-3957`, `_PATH_HOST_*_KEY_FILE`), testé : sortie `IN SSHFP 1 1 ...` et `1 2 ...`. Message `matching host key fingerprint found in DNS` : `dns.c:285 debug("matching host key fingerprint found in DNS");`. Confiance implicite seulement si secure : `sshconnect.c:1700-1704` `DNS_VERIFY_MATCH && DNS_VERIFY_SECURE`; `ssh_config.5`: "Insecure fingerprints will be handled as if this option was set to ask." `ssh-keyscan -D` : `ssh-keyscan.c:768`.
- Debian 13 = OpenSSH 10.0 (testé), Ubuntu 24.04 = 9.6 (non relancé, valeur connue de la distro : unverified ici).

## Tests

- `docker run --rm debian:trixie` avec openssh-server 10.0p2 : `sshd -t` sur la config complète de l'article (00-hardening.conf) rc=0; `sshd -T` conforme; `sshd -T -C` avec et sans adresse bastion; `UsePrivilegeSeparation sandbox` (warning Deprecated, rc=0); `AllowGroups admin@1.2.3.4` accepté syntaxiquement (rc=0, l'effet de non-match est lu dans `auth.c`, non rejoué avec une vraie connexion); alias `ChallengeResponseAuthentication` rc=0; `ssh -Q` ; `ssh-keygen -r`; `ssh-keygen -t ed25519-sk -O verify-required` (démarre, attend l'authenticator). Sortie brute : `/private/tmp/claude-503/-Users-jeremy-Documents-perso-git-pixibixi-github-io/e8c9ab85-17fa-4b17-b560-c53b7b061d6d/scratchpad/work/linux__security__hardening_sshd/out.txt`.
- Non testé : 10.4 réel (rejet de `UsePrivilegeSeparation`) lu dans le source seulement; Ubuntu 24.04 (9.6); `ssh -v` contre un vrai SSHFP signé DNSSEC; `trust-ad` glibc.
- Freshness : OpenSSH master à `69e2d5d1`, dernier tag `V_10_6_P2`. Rien trouvé qui contredise un claim. Note hors article : master gère maintenant une clé d'hôte ML-DSA (`_PATH_HOST_MLDSA44_ED25519_KEY_FILE`) que `ssh-keygen -r` sans `-f` n'imprime pas (seulement RSA, ECDSA, ED25519).

Tally: claims=41 ERROR=0 OUTDATED=0 IMPRECISE=2
