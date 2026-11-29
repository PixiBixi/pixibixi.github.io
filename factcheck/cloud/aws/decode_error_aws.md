---
article: docs/cloud/aws/decode_error_aws.md
checked: '2026-11-29'
commit: 715b3895a0a835143264a72a6d452ae5ee085978
sources:
- repo: botocore
  path: botocore/data/sts/2011-06-15/service-2.json
  lines: operations.DecodeAuthorizationMessage, shapes.DecodeAuthorizationMessageRequest/Response,
    shapes.encodedMessageType
  ref: origin/HEAD (develop)
  commit: 56fba55e9b185fdd21ecdcab60d582cc3df29f7c
unpinned: 2
---

# docs/cloud/aws/decode_error_aws.md

Date de l'article: pas de date en front matter (non recherchee, sujet stable).

| Severity | Line | Article | Actual |
|---|---|---|---|
| IMPRECISE | docs/cloud/aws/decode_error_aws.md:16 | "nous avons besoin de aws-cli, jq" | Il faut aussi la permission IAM `sts:DecodeAuthorizationMessage` pour le principal qui lance la commande, sinon la commande echoue en AccessDenied. `botocore/data/sts/2011-06-15/service-2.json @ 56fba55e`: "To decode an authorization status message, a user must be granted permissions through an IAM policy to request the DecodeAuthorizationMessage (sts:DecodeAuthorizationMessage) action." Et `gsed` (GNU sed, `brew install gnu-sed`) est requis mais non cite. |
| IMPRECISE | docs/cloud/aws/decode_error_aws.md:20-22 | fonction `decode_aws` (`jq .DecodedMessage`, `${error:1: -1}`, `gsed 's\|\\"\|"\|g'`) | Le contournement fonctionne pour un message simple (teste), mais il est fragile: `DecodedMessage` est une string JSON, `jq -r .DecodedMessage \| jq .` fait la meme chose sans `gsed` ni decoupage de quotes. Avec `echo` de bash, un message contenant des `\\` dans une valeur ressort double-echappe (teste: `line1\\nx` devient `line1\\\\nx` sous bash, correct sous zsh dont `echo` interprete les backslashes). Aussi `$@` non quote. |
| IMPRECISE | docs/cloud/aws/decode_error_aws.md:26 | "Nous pouvons pipe l'output vers fx" | `fx` n'est ni installe ni presente dans le snippet (pas de `\| fx` montre), outil non cite dans les prerequis. |
| IMPRECISE | docs/cloud/aws/decode_error_aws.md:30 | "la polirique n'a pas la rule pour monter le volume EBS" | Source missing: la conclusion repose sur la capture (`decoded_aws_message.webp`), non verifiable. Le champ `explicitDeny` distingue deny explicite et absence d'allow (service-2.json: "Whether the request was denied due to an explicit deny or due to the absence of an explicit allow"). Typos: "polirique", "probleme". |

## Tests

- `aws --version`: aws-cli/2.38.3, la sous-commande `sts decode-authorization-message --encoded-message` existe (param `EncodedMessage` requis, max 10240 caracteres, sortie `DecodedMessage` string, dans service-2.json).
- `decode_aws` exécutée avec un `aws` mocké (sortie `{"DecodedMessage": "{\"allowed\":false,...}"}`) sous bash et zsh: JSON valide produit; difference d'echappement sur `\\` entre bash et zsh (voir ligne 20-22). Pas d'appel AWS reel (pas de message encode reel; celui du snippet est un exemple).
- Freshness: l'operation est inchangee et stable dans botocore; aucune mention time-bound dans l'article.

Tally: claims=8 ERROR=0 OUTDATED=0 IMPRECISE=4
