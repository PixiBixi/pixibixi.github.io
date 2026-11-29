---
article: docs/web/mail/exim_manage_dkim.md
checked: '2026-11-29'
commit: dce619135f48c108a6806a46d08f42fd0244b5ac
sources:
- repo: exim4-debian
  path: debian/debconf/conf.d/transport/30_exim4-config_remote_smtp_smarthost
  lines: 52 (aucune macro DKIM_*)
  ref: origin/13_trixie
  commit: 52fc8eb14d26af5a8b3be0e9b842882692d2f80b
- repo: exim4-debian
  path: debian/debconf/conf.d/acl/40_exim4-config_check_data
  lines: 14-19
  ref: origin/13_trixie
  commit: 52fc8eb14d26af5a8b3be0e9b842882692d2f80b
- repo: exim4-debian
  path: debian/README.Debian.xml
  lines: 765-790
  ref: origin/13_trixie
  commit: 52fc8eb14d26af5a8b3be0e9b842882692d2f80b
- repo: exim4-debian
  path: debian/debconf/update-exim4.conf
  lines: 325-340
  ref: origin/13_trixie
  commit: 52fc8eb14d26af5a8b3be0e9b842882692d2f80b
- repo: exim
  path: doc/doc-docbook/spec.xfpt
  lines: 6855-6862 (dsearch), 41822-41935 (DKIM signing options)
  ref: origin/exim-4.98+fixes
  commit: 4338bbe48a80dbfb7d75cbb8ac4789b02720f15e
- repo: exim
  path: src/src/functions.h
  lines: 1307-1342 (Tainted filename)
  ref: origin/exim-4.98+fixes
  commit: 4338bbe48a80dbfb7d75cbb8ac4789b02720f15e
unpinned: 7
---

# docs/web/mail/exim_manage_dkim.md

Article date : 2026-02-21 (premier commit). Version testee : Exim 4.98.2 (Debian 13 trixie), qui est toujours la version du paquet trixie au 2026-11-29 (`debian/changelog` : `exim4 (4.98.2-1+deb13u6) trixie-security`). Rien dans le ChangeLog 4.99 / 4.99.1 ne touche une affirmation de l'article (les entrees DKIM sont des correctifs de crash et de parsing en verification).

Resultat : 0 erreur. Le coeur technique (macros, taint, dsearch, signature sans erreur si la cle manque, Ed25519 + RSA) est exact et a ete rejoue dans un conteneur.

| Severity | Line | Article | Actual |
|---|---|---|---|
| IMPRECISE | docs/web/mail/exim_manage_dkim.md:25 | "1024 bits est le minimum toléré par la RFC 8301, plus la recommandation" | La phrase est ambigue ("plus la recommandation"). RFC 8301 : MUST 1024, SHOULD 2048. Citation : "Signers MUST use RSA keys of at least 1024 bits for all keys.  Signers SHOULD use RSA keys of at least 2048 bits." (<https://www.rfc-editor.org/rfc/rfc8301.txt>, section 3.2). Meme texte dans `doc/doc-docbook/spec.xfpt:41868-41870 @ origin/exim-4.98+fixes`. |
| IMPRECISE | docs/web/mail/exim_manage_dkim.md:21 | "Les macros `DKIM_*` sont celles du paquet Debian `exim4`, qui les branche sur le transport `remote_smtp`." | Vrai, mais condition non dite : le transport `remote_smtp_smarthost` (config `smarthost` ou `satellite`) n'a aucune macro `DKIM_*`, donc sur ces types de config la signature n'a pas lieu, sans erreur. `debian/debconf/conf.d/transport/30_exim4-config_remote_smtp:23-24 @ origin/13_trixie` : `.ifdef DKIM_DOMAIN` / `dkim_domain = DKIM_DOMAIN`. Le fichier `30_exim4-config_remote_smtp_smarthost` ne contient que `IGNORE_SMTP_LINE_LENGTH_LIMIT` (ligne 52). A preciser : valable pour `dc_eximconfig_configtype='internet'`. |
| IMPRECISE | docs/web/mail/exim_manage_dkim.md:94 | "DMARC, que Gmail et Yahoo exigent pour les gros expéditeurs depuis 2024" | Gmail confirme : "Starting February 1, 2024, email senders who send more than 5,000 messages per day to Gmail accounts must meet the requirements in this section" (<https://support.google.com/a/answer/81126>) et "Set up DMARC email authentication for your sending domain". Yahoo : source missing, non verifie (non valide). |

## Affirmations verifiees sans ecart

- Les 4 macros (`DKIM_CANON`, `DKIM_DOMAIN`, `DKIM_SELECTOR`, `DKIM_PRIVATE_KEY`) sont bien cablees sur `remote_smtp` (`30_exim4-config_remote_smtp:23-37`), et `exim4 -bP transport remote_smtp` les affiche (`dkim_canon = relaxed`, `dkim_domain = ${lc:${domain:$h_from:}}`, `dkim_selector = s2026`, `dkim_private_key = ...`). Note : `-bP` liste aussi les options DKIM non definies (`dkim_hash = sha256`, `dkim_strict =`), donc le `grep dkim` ne distingue pas "positionne" de "vide".
- Exim upstream : `dkim_domain`, `dkim_selector`, `dkim_private_key`, `dkim_canon` sont des options du transport smtp (`spec.xfpt:41822-41935`). `dkim_canon` vaut `relaxed` quand il n'est pas defini : `DKIM_CANON = relaxed` est redondant mais inoffensif.
- Chemins des macros locales : split = fichier dans `/etc/exim4/conf.d/main`, `000_localmacros` conseille ("`000_localmacros` is a possible name, guaranteeing first order", `README.Debian.xml:781-782`) ; non split = `/etc/exim4/exim4.conf.localmacros` lu avant le template (`update-exim4.conf:334-337`).
- Taint : `Tainted filename` apparait dans `src/src/functions.h:1307 @ origin/exim-4.98+fixes` ; absent de 4.93, present en 4.94 (ChangeLog 4.94 : "JH/05 Regard command-line receipients as tainted."). Resultat du test : `Tainted filename '/etc/exim4/dkim/example.com.s2026.pem'` puis `unable to open file for reading`, et le mail part non signe (voir Tests).
- dsearch : "The result is regarded as untainted." (`spec.xfpt:6861`). `ret=full` et `filter=file` fonctionnent comme decrit (test A).
- `dkim_private_key` vide, `0` ou `false` => pas de signature, sans erreur : "be "0", "false" or the empty string, in which case the message will not be signed. This case will not result in an error" (`spec.xfpt:41861-41863`). `dkim_selector` vide => "DKIM signing is not done for this domain, and no error will result" (`spec.xfpt:41842-41843`).
- Signature sur le domaine du `From` plutot que l'enveloppe : confirme par le test (`From: Test <a@example.com>`, enveloppe `bounce@example.com` ; cas `other.org` sans cle => non signe).
- RFC 6376 3.6.1 `t=y` : "Verifiers MUST NOT treat messages from Signers in testing mode differently from unsigned email, even should the signature fail to verify." (<https://www.rfc-editor.org/rfc/rfc6376.txt:1558-1560>).
- ADSP (RFC 5617) et DomainKeys (RFC 4870) sont `"status": "HISTORIC"` (<https://www.rfc-editor.org/rfc/rfc5617.json>, <https://www.rfc-editor.org/rfc/rfc4870.json>).
- Ed25519 : record `k=ed25519` avec la cle brute (`tail -c +13 | base64`) : "openssl pkey -outform DER -pubout -in dkim_ed25519.private | tail -c +13 | base64" (`spec.xfpt:41908`) ; "for EC keys it is the base64 of the pure key; no ASN.1 wrapping" (`spec.xfpt:41797`). Conseil de garder la RSA : "users should consider dual-signing ... for some transition period" (`spec.xfpt:41896-41898`). Liste de selecteurs `a : b` : exemple `dkim_selector = ec_sel : rsa_sel` (`spec.xfpt:41846`).
- `IGNORE_SMTP_LINE_LENGTH_LIMIT` : message exact `maximum allowed line length is 998 octets, got $max_received_linelength` (`40_exim4-config_check_data:14-19`), effet en sortie `message_linelength_limit = 1G` (`30_exim4-config_remote_smtp:62-65`) : "If overlong mails are accepted on incoming mail send them out, too." Valeur `1` OK (le test est `.ifdef`, la valeur ne compte pas).

## Tests

- Conteneur `debian:trixie` + `exim4-daemon-light` 4.98.2 (`exim4 -bV` : "Exim version 4.98.2 #2 built 11-Nov-2026"), config split `internet`, macros copiees de l'article dans `/etc/exim4/conf.d/main/000_localmacros`, `update-exim4.conf`, puis envoi reel vers un puits SMTP python (routage `hubbed_hosts`). Les messages recus ont ete verifies avec dkimpy + pynacl, avec les records DNS servis par les cles generees par les commandes de l'article.
  - A. Config de l'article, `From: a@example.com`, cle presente : 1 signature `a=rsa-sha256; d=example.com; s=s2026`, `dkim.verify` = True. OK.
  - B. Meme config, `From: a@other.org` (pas de cle) : 0 signature, aucune entree dans `paniclog`, livraison `C="250 ok"`. OK ("sans signature, sans erreur").
  - C. `DKIM_PRIVATE_KEY = /etc/exim4/dkim/$dkim_domain.$dkim_selector.pem` (sans dsearch) : message livre non signe, `mainlog` : `Tainted filename '/etc/exim4/dkim/example.com.s2026.pem'`, `unable to open file for reading: ...`. OK.
  - D. `DKIM_SELECTOR = s2026-ed : s2026` avec la cle Ed25519 generee comme dans l'article : 2 signatures (`a=ed25519-sha256; s=s2026-ed` et `a=rsa-sha256`), les 2 verifient (`DKIM(m).verify(0)` et `verify(1)` = True, record Ed25519 `v=DKIM1; k=ed25519; p=<tail -c +13 | base64>`). OK.
  - E. `DKIM_SELECTOR` non defini : message non signe, sans erreur. OK.
- Snippet du record TXT (ligne 38-41) : exécute dans le conteneur ; sortie `s2026._domainkey.example.com. 3600 IN TXT ( "v=DKIM1; k=rsa; p=" "MIIBIjAN..." "..." )`, insere dans une zone de test, `named-checkzone example.com` : `zone example.com/IN: loaded serial 1` / `OK`. Les chaines font 250 caracteres (< 255). OK (necessite GNU `base64 -w0`, donc Linux, pas macOS).
- Commandes openssl de generation RSA 2048 / Ed25519 (lignes 29, 107) : executees, OK. `chown root:Debian-exim` + `chmod 640` : exim (utilisateur `Debian-exim`) lit bien les cles.
- `dig +short TXT` non rejoue (pas de DNS public pour un domaine de test).
- Freshness : tags exim 4.99, 4.99.1 et paquet Debian trixie 4.98.2-1+deb13u6 lus ; aucun changement sur les macros Debian, le taint ou `dsearch`. Non verifie : la regle Yahoo (source non lue), `Authentication-Results: dkim=pass header.d=` chez Gmail (comportement externe, non rejoue).

Tally: claims=26 ERROR=0 OUTDATED=0 IMPRECISE=3
