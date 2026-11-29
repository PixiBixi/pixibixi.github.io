---
article: docs/hardware/server/hp/run_old_ilo.md
checked: '2026-11-29'
commit: 1e036faa450634ba7a52921b4142dd3e65993635
sources: []
unpinned: 7
---

# docs/hardware/server/hp/run_old_ilo.md

Article daté du 2022-12-27 (git). Pas de code source upstream (firmware propriétaire, pas de clone local). Les claims ne sont vérifiables que par témoignages de forum HPE, donc non validés.

| Severity | Line | Article | Actual |
|---|---|---|---|
| IMPRECISE | docs/hardware/server/hp/run_old_ilo.md:13 | "Quel calvère pour lancer un vieil ILO..." / "Il faut télécharger un JAR ici : http://IP_ILO/M2.JAR" | Les threads HPE associent `M2.JAR` au Virtual KVM/Media des cartes LO100 (DL120 G6), pas à iLO 2 : "the applet failed with Missing required Permissions manifest attribute for M2.JAR" (<https://community.hpe.com/t5/server-management-remote-server/can-not-use-the-virtual-kvm-media-viewer-lights-out-100-card-on/m-p/6783800>). Pour iLO 2 la doc citée parle de JRE 1.4.2 / 1.5 / 1.6 et d'applets différentes. L'article ne dit pas quelle génération (LO100, iLO 1, iLO 2) expose M2.JAR : source missing pour iLO/iLO 2. |
| IMPRECISE | docs/hardware/server/hp/run_old_ilo.md:11 | "nécessite Windows 7 et une ancienne version de Java ... Java 6/7" et ligne 13 "obligatoirement un Windows 7" | Aucune source ne dit Windows 7 obligatoire. Les threads parlent de JRE 1.4.2 (iLO 2), 1.5, 1.6, et d'un blocage spécifique à JRE 1.7.0_51 corrigé par l'Exception Site List du Java Control Panel. "obligatoirement" est non sourcé, et Java 6/7 n'est pas la plage unique (1.4.2/1.5 cités pour iLO 2). |
| IMPRECISE | docs/hardware/server/hp/run_old_ilo.md:14-17 | message "JavaScript has been disabled or is not supported by your web browser which is needed by the Virtual KVM/Media applet" | Message non retrouvé dans les résultats de recherche : source missing. Non validé. |
| IMPRECISE | docs/hardware/server/hp/run_old_ilo.md:26 | "L'URL est case-sensitive." | Non sourcé. Plausible (serveur embarqué), non vérifiable sans matériel. Source missing. |
| IMPRECISE | docs/hardware/server/hp/run_old_ilo.md:29 | "On rentre alors son IP ILO et son identifiant et tout est ok" | Le fix réel documenté pour les erreurs JAR récentes est l'Exception Site List Java ("put the LO100 URL into the Exception Site List in the Security page of the Java Control Panel"), non mentionnée. Le "tout est ok" dépend de la version de Java. |
| IMPRECISE | docs/hardware/server/hp/run_old_ilo.md:11 | "Pour les vieilles générations d'iLO sans HTML5, la seule alternative viable est une VM Windows 7 avec Java 6/7" | "seule alternative" non sourcé : des threads citent le lancement direct du JAR avec Java, ou l'iLO CLI (mount virtual media en ligne de commande). |

## Tests

- git log --diff-filter=A : date de création 2022-12-27.
- Recherche web (HPE community) sur M2.JAR, le message JavaScript et les versions Java : association M2.JAR/LO100 et Java 1.4.2/1.5/1.6/1.7.0_51 trouvée, message JavaScript et case-sensitivity introuvables.
- Snippets : aucun exécutable (une URL, pas de commande). Pas de clone upstream, pas de ledger factcheck existant pour cet article.
- Freshness : matériel EOL, pas de release à suivre.

Tally: claims=6 ERROR=0 OUTDATED=0 IMPRECISE=6
