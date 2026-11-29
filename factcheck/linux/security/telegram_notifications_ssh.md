---
article: docs/linux/security/telegram_notifications_ssh.md
checked: '2026-11-29'
commit: ff86d056575003ddf452732eb3a658c91c82d819
sources: []
unpinned: 5
---

# docs/linux/security/telegram_notifications_ssh.md

Aucune erreur trouvée. 2 sources non épinglables (docs Telegram en ligne : <https://core.telegram.org/bots/api> et <https://core.telegram.org/bots/features>), lues le 2026-11-29.

| Severity | Line | Article | Actual |
|---|---|---|---|
| (aucune) | | | |

Claims vérifiés (17) :

- pam_exec passe l'environnement PAM + items : `modules/pam_exec/pam_exec.8.xml:62` @ origin/master "The child's environment is set to the current PAM environment list" ; `PAM_TYPE` documenté avec `open_session` et `close_session` (l.71-74). Donc ni `SSH_CLIENT` ni `USER`, mais `PAM_USER` (liste `env_items` de pam_exec.c:63-67).
- `SSH_CONNECTION` dans l'env PAM : `auth-pam.c:762` "Put SSH_CONNECTION in the PAM environment too" (`pam_putenv`).
- pam_exec attend le script : `pam_exec.c:282` `waitpid (pid, &status, 0)`.
- `seteuid` existe : pam_exec.8.xml:178-185.
- Format "client_ip client_port server_ip server_port" : auth-pam.c:763.
- Telegram : BotFather ancre `#botfather` et `/newbot` ("Use the `/newbot` command to create a new bot."), token "can be used by anyone to control your bot"; `parse_mode`, `link_preview_options` présents dans sendMessage, `disable_web_page_preview` absent du tableau sendMessage ; Markdown "This is a legacy mode, retained for backward compatibility." ; HTML `<a href>` supporté ; `message.chat.id` via getUpdates (ne marche pas si un webhook est défini, non mentionné dans l'article, non bloquant).
- curl `-K` accepte `url` et `data-urlencode` en config, un argument en ligne de commande est visible via `ps` (comportement standard).

## Tests

- Serveur HTTP local + curl 8.22.0 avec le `curl.conf` du type de l'article et les 3 `--data-urlencode` en ligne de commande : requête reçue `chat_id=123&text=a+%26+b+%2Bc&parse_mode=HTML&link_preview_options=%7B%22is_disabled%22%3Atrue%7D`, rc=0. Confirme la fusion config + CLI et l'encodage de `&` et `+`.
- `read -r CLIENT_IP _ SRV_IP _ <<< "$SSH_CONNECTION"` : extrait bien client et serveur (testé sous bash 5).
- `date "+%d %b %Y %H:%M"` OK. Non testé : sshd + pam_exec réels (pas de conteneur lancé), et le comportement `seteuid` selon l'uid réel de sshd.
- Fraîcheur : pas de release pam/openssh/curl invalidant une claim relevée.

Tally: claims=17 ERROR=0 OUTDATED=0 IMPRECISE=0
