---
article: docs/cloud/aws/glossaire.md
checked: '2026-11-29'
commit: d39b6cc9970aa960a73ceba70d26803b6eb75796
sources: []
unpinned: 6
---

# docs/cloud/aws/glossaire.md

Article cree le 2022-08-30, derniere modification de contenu 2026-08-22 (git). Pas de code source upstream applicable (glossaire de services managés), vérification contre la doc AWS officielle.

| Severity | Line | Article | Actual |
|---|---|---|---|
| ERROR | docs/cloud/aws/glossaire.md:33 | `CloudSearch` / `Elastic Search` / lien vers `AmazonS3/.../Welcome.html` | Le lien pointe vers la doc S3, pas CloudSearch (bon lien : `https://docs.aws.amazon.com/cloudsearch/latest/developerguide/what-is-cloudsearch.html`). CloudSearch n'est pas Elasticsearch : "Amazon CloudSearch is a fully managed service in the cloud that makes it easy to set up, manage, and scale a search solution for your website or application." L'équivalent managé d'Elasticsearch est OpenSearch Service. |
| OUTDATED | docs/cloud/aws/glossaire.md:33 | `CloudSearch` listé comme service courant | "Amazon CloudSearch is no longer available to new customers. Existing customers of Amazon CloudSearch can continue to use the service as usual." (<https://docs.aws.amazon.com/cloudsearch/latest/developerguide/what-is-cloudsearch.html>). Un lecteur ne peut plus le créer, AWS oriente vers OpenSearch Service. |
| ERROR | docs/cloud/aws/glossaire.md:39 | `SQS` / `RabbitMQ` | SQS est une file de messages managée propriétaire, pas un broker AMQP. Le service managé RabbitMQ est Amazon MQ : "Amazon MQ is a managed message broker service for Apache ActiveMQ Classic and RabbitMQ" (<https://docs.aws.amazon.com/amazon-mq/latest/developer-guide/welcome.html>). Migrer une appli RabbitMQ vers SQS impose de réécrire le code. |
| OUTDATED | docs/cloud/aws/glossaire.md:36 | `ElastiCache` / `Redis / Memcached` | "Amazon ElastiCache works with the Valkey, Memcached, and Redis OSS engines." (<https://docs.aws.amazon.com/AmazonElastiCache/latest/dg/WhatIs.html>). Valkey manque. |
| IMPRECISE | docs/cloud/aws/glossaire.md:25 | `S3 Glacier` lien `AmazonS3/.../Welcome.html` | Le lien est identique à celui de S3, pas une doc Glacier. Glacier est aussi une famille de classes de stockage S3 (Glacier Instant Retrieval, Flexible Retrieval, Deep Archive) en plus du service S3 Glacier historique. Source manquante sur le lien cible exact. |
| IMPRECISE | docs/cloud/aws/glossaire.md:32 | `AuroraDB` | Le nom officiel est "Amazon Aurora" (la doc cible `AuroraUserGuide`), pas "AuroraDB". Compatible MySQL / PostgreSQL : correct. |
| IMPRECISE | docs/cloud/aws/glossaire.md:45 | `VPC` / `Interconnection de EC2` | VPC est un réseau virtuel privé et isolé (sous-réseaux, routage, security groups), pas une simple interconnexion d'EC2. Il héberge aussi RDS, EKS, etc. Source manquante (lien marketing `aws.amazon.com/fr/vpc/` non relu). |
| IMPRECISE | docs/cloud/aws/glossaire.md:35 | `EKS` lien vers un whitepaper "overview-deployment-options" | La définition Kubernetes managé est correcte, le lien est un whitepaper et non la doc EKS (`docs.aws.amazon.com/eks/`). |

## Tests

- Lecture de la page CloudSearch, ElastiCache et Amazon MQ (WebFetch, 2026-11-29) : constats ci-dessus.
- Pas de snippet exécutable dans l'article (tableaux uniquement).
- Liens non tous testés en HTTP, seule la cohérence cible/service a été relue sur les URL (S3 Welcome réutilisée pour Glacier et CloudSearch).
- Non vérifiés (source manquante) : EC2, Lambda, EBS, DynamoDB, RDS, Route53, Direct Connect, Aurora. Définitions génériques, pas de contradiction trouvée.

Tally: claims=17 ERROR=2 OUTDATED=2 IMPRECISE=4
