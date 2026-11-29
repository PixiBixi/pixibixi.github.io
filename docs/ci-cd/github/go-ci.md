---
description: Une CI GitHub Actions pour un projet Go avec go test -race, rapport JUnit gotestsum, build multi-plateforme, golangci-lint, gocritic, govulncheck, CodeQL, suggestions reviewdog en PR et release calculée par svu.
tags:
  - GitHub Actions
  - Go
  - CI/CD
  - golangci-lint
  - gocritic
---

# CI GitHub Actions pour Go : tests, lint, sécurité et release

Une CI Go demande plus que `go test`. Il faut tester sur plusieurs plateformes, linter, scanner les vulnérabilités et laisser le type de commit déclencher la release. Les workflows viennent du repo public [gopen](https://github.com/PixiBixi/gopen) et les mesures de lint de [klens](https://github.com/PixiBixi/kubectl-klens), un plugin kubectl qui manipule des objets Kubernetes.

!!! tip "Le socle de durcissement est traité à part"
    Épinglage par SHA, `permissions:`, `persist-credentials`, injection de template, zizmor et actionlint ne dépendent pas du langage et vivent dans [Durcir une CI GitHub Actions](hardening.md). Tous les workflows ci-dessous les appliquent, sauf govulncheck : son action fait elle-même son checkout (sans `persist-credentials: false`) et installe l'outil en `@latest`.

## Le flux des workflows

![Flow CI](ci-flow.svg)

## Vue d'ensemble

8 workflows, un rôle par fichier. GoReleaser, qui publie la release, a [son propre article](goreleaser.md).

| Workflow | Rôle | Déclencheur |
|----------|------|-------------|
| `ci.yml` | `go mod verify`, `go test -race` avec rapport JUnit et couverture, build matrice ubuntu/macos/windows | push, PR |
| `lint.yml` | golangci-lint v2 | push, PR |
| `govulncheck.yml` | CVE sur les dépendances et la toolchain | push, PR |
| `go-format.yml` | goimports, suggestions inline en PR | push, PR |
| `markdownlint.yml` | markdownlint sur les `.md`, suggestions inline via reviewdog | push, PR |
| `github-actions.yml` | zizmor, audit des workflows eux-mêmes | push, PR |
| `codeql.yml` | CodeQL sur le code du repo | push, PR, hebdomadaire |
| `release.yml` | tag calculé par svu, puis GoReleaser | push sur `main`, tag `v*` |

## Test et build multi-plateforme

2 jobs dans `ci.yml`. Le premier teste, le second vérifie que le binaire compile sur les 3 OS.

```yaml title=".github/workflows/ci.yml"
permissions:
  contents: read

jobs:
  test:
    runs-on: ubuntu-24.04
    steps:
      - uses: actions/checkout@3d3c42e5aac5ba805825da76410c181273ba90b1 # v7.0.1
        with:
          persist-credentials: false
      - uses: actions/setup-go@b7ad1dad31e06c5925ef5d2fc7ad053ef454303e # v7.0.0
        with:
          go-version-file: go.mod
      - run: go mod verify
      - run: go build -v ./...
      - run: go test -race ./...

  build:
    runs-on: ${{ matrix.os }}
    strategy:
      matrix:
        os: [ubuntu-24.04, macos-26, windows-2025]
    steps:
      - uses: actions/checkout@3d3c42e5aac5ba805825da76410c181273ba90b1 # v7.0.1
        with:
          persist-credentials: false
      - uses: actions/setup-go@b7ad1dad31e06c5925ef5d2fc7ad053ef454303e # v7.0.0
        with:
          go-version-file: go.mod
      - run: go build -v -o gopen${{ matrix.os == 'windows-2025' && '.exe' || '' }} .
```

3 choix qui comptent :

- `go-version-file: go.mod` : la version de Go vient du `go.mod`, pas d'une valeur hardcodée qui dérive. Une seule source de vérité.
- `go test -race` : le détecteur de data races coûte un peu de temps CPU mais attrape des bugs de concurrence qu'aucun test classique ne voit.
- `go mod verify` : confirme que les modules téléchargés correspondent au hash du `go.sum` avant de compiler.

!!! note "Pourquoi séparer test et build ?"
    Le job `test` tourne une fois sur Linux (rapide, avec `-race`). Le job `build` vérifie juste la compilation cross-OS. Inutile de rejouer toute la suite de tests trois fois quand seul le build est OS-dépendant.

## Lire un test en échec sans ouvrir les logs

Quand `go test` échoue, la PR n'affiche qu'un job rouge et il faut aller chercher le `--- FAIL` au milieu des logs. GitLab règle ça avec `artifacts:reports:junit`, qui liste les tests en échec dans la merge request. GitHub Actions n'a pas d'équivalent natif. Ici [gotestsum](https://github.com/gotestyourself/gotestsum) produit le rapport JUnit et [action-junit-report](https://github.com/mikepenz/action-junit-report) le lit.

```yaml title=".github/workflows/ci.yml"
      - name: Tests
        run: go run gotest.tools/gotestsum@v1.13.0 --junitfile junit.xml -- -race -coverprofile=coverage.out ./...
      - name: Test report
        if: ${{ !cancelled() }}
        uses: mikepenz/action-junit-report@8a133bfa3ecb0ea9024c1e2ae788b4c25f6cdb9d # v6.6.2
        with:
          report_paths: junit.xml
          annotate_only: true
      - name: Coverage summary
        run: |
          {
            echo '### Coverage'
            echo '```'
            go tool cover -func=coverage.out | tail -n 1
            echo '```'
          } >> "$GITHUB_STEP_SUMMARY"
```

4 choix qui comptent :

- `go run ...@v1.13.0` : gotestsum est épinglé comme une action et tourne sans step d'installation ni `PATH` à régler. Tout ce qui suit `--` part à `go test`, qui ne reçoit alors plus la liste de packages par défaut : le `./...` doit être écrit.
- `annotate_only: true` : sans lui, l'action crée un check run et demande `checks: write`. Le `GITHUB_TOKEN` d'une PR ouverte depuis un fork reste en lecture seule et le step échouerait. Avec l'option, les échecs arrivent en annotations et dans le résumé du job, et le workflow garde `contents: read`.
- `if: ${{ !cancelled() }}` : le rapport sert justement quand les tests échouent, alors que par défaut un step ne tourne qu'après un succès.
- La couverture n'a pas de `if:` : le total d'une suite rouge n'apprend rien.

`$GITHUB_STEP_SUMMARY` affiche le total de couverture dans le résumé du run, sans service tiers ni token. Pour suivre l'évolution de la couverture PR par PR, il faut un service comme Codecov ou SonarCloud.

## Lint

golangci-lint fait tourner des dizaines de linters en un seul passage, avec un seul binaire à installer et une seule config à maintenir. On épingle sa version pour que la CI soit reproductible : un nouveau linter activé par une mise à jour ne doit pas casser une PR sans qu'on l'ait décidé.

```yaml title=".github/workflows/lint.yml"
- uses: golangci/golangci-lint-action@ba0d7d2ec06a0ea1cb5fa41b2e4a3ab91d21278a # v9.3.0
  with:
    version: v2.15.0
```

Avec `pinDigests: true` dans Renovate, ce `version:` doit être exclu du pinning, sinon il bloque la mise à jour des actions : voir [Durcir une CI GitHub Actions](hardening.md).

La config vit dans `.golangci.yml`. Le principe : partir du set standard, ajouter ce qui apporte de la valeur et **justifier chaque exclusion en commentaire** pour que le prochain qui lit comprenne pourquoi.

```yaml title=".golangci.yml"
version: "2"

linters:
  default: standard   # govet, staticcheck, errcheck, ineffassign, unused
  enable:
    - bodyclose        # response body non fermé = fuite de connexion
    - errorlint        # comparaisons d'erreurs cassées par le wrapping %w
    - forcetypeassert  # type assertion sans le ok, => panic potentiel
    - gosec            # scan sécurité
    - misspell
    - perfsprint       # fmt.Sprintf remplaçable par plus rapide
    - revive
  settings:
    gosec:
      excludes:
        - G204 # subprocess avec variable : gopen exec git/open sans shell,
        #        les args passent en argv séparés, pas d'injection possible
  exclusions:
    rules:
      # gosec sur les tests est bruyant (perms de fichiers) et hors runtime
      - path: _test\.go
        linters:
          - gosec
```

!!! warning "Ne pas désactiver un linter pour faire passer la CI"
    Une exclusion sans commentaire, c'est de la dette. Soit le linter a raison et on corrige, soit il a tort dans ce contexte précis et on écrit pourquoi. `G204` ci-dessus est un cas légitime : le binaire n'invoque jamais de shell.

### Repérer les copies de gros structs avec gocritic

Le set standard ne dit rien des copies de structs. Sur un projet qui manipule des objets Kubernetes, ça compte : un `corev1.Pod` pèse 1192 octets, un `Node` 768, un `Container` 408, mesuré au `unsafe.Sizeof`. Un `for _, p := range pods` copie donc 1,2 ko par tour et un helper qui prend un `corev1.Pod` en paramètre le recopie à chaque appel.

Le tag `performance` de [gocritic](https://go-critic.com/) attrape exactement ça, via `rangeValCopy` et `hugeParam`. Il n'est pas activé par défaut :

```yaml title=".golangci.yml"
linters:
  enable:
    - gocritic
  settings:
    gocritic:
      enabled-tags:
        - performance
      settings:
        hugeParam:
          # Défaut 80 : flague aussi les structs de config qu'on passe
          # volontairement par valeur et qu'on copie une fois par process.
          # 256 garde le check braqué sur les objets d'API.
          sizeThreshold: 256
```

Le seuil est le réglage à ne pas laisser par défaut. À 80, le linter réclame aussi des pointeurs sur les structs de configuration qui traversent toutes les signatures : sur `klens`, un `Flags` de 104 octets et un `App` de 96. Or elles sont copiées une fois par exécution. Les passer en pointeur touchait 25 signatures de fonctions pour zéro gain, en ouvrant au passage la porte à une mutation accidentelle de flags partagés.

Le plus intéressant, c'est que corriger les 30 sites trouvés sur klens n'a **rien accéléré**. Mesuré sur un cluster de production de 6400 pods, 5 exécutions, médianes :

| Commande | Temps | RSS max |
|---|---|---|
| `privileged -A` | 3,59 s → 3,53 s | 354 → 356 MiB |
| `images -A` | 3,31 s → 3,59 s | 372 → 372 MiB |

Aucun gain mesurable, `images -A` sort même plus lent après la correction, un écart que 5 exécutions ne suffisent pas à départager. Le calcul de départ, « 56 Mo recopiés par exécution », était juste et hors sujet : 56 Mo de `memcpy`, c'est quelques millisecondes face aux 3,5 s d'une exécution, passées surtout à attendre l'apiserver. Ces copies vivent sur la pile puis sont réutilisées, donc elles n'apparaissent même pas dans le RSS de pointe, dominé par le graphe d'objets décodés.

Ce que le check apporte quand même : il empêche de réintroduire le motif là où il *coûterait* vraiment, dans une slice de `Pod` à durée de vie longue ou une boucle imbriquée.

!!! warning "Un finding de linter n'est pas un gain de perf"
    `hugeParam` et `rangeValCopy` disent qu'une copie existe, pas qu'elle coûte. Sur un binaire dont le temps part en attente réseau, la réponse est souvent « rien du tout ». On mesure avant d'annoncer un gain et quand le gain n'existe pas, le commit se type `chore`, pas `perf`.

### Faire afficher tous les findings de golangci-lint

Celui-là vaut pour tous les linters, pas seulement gocritic. Par défaut, golangci-lint **cache une partie de ce qu'il trouve** : 50 findings par linter et surtout 3 occurrences par message identique.

Chaque copie d'un `Pod` produit le même message avec les mêmes `1192 bytes`, mais golangci-lint n'en affiche que 3. On corrige les 3, on relance, 3 nouveaux apparaissent. Sur `klens`, le premier passage annonçait 25 problèmes pour 30 sites réels : des fichiers entiers n'étaient jamais sortis et la correction paraissait finie alors qu'il en restait.

```yaml title=".golangci.yml"
issues:
  # Les défauts (50 par linter, 3 par message identique) masquent les répétitions :
  # un lot de findings au texte identique paraît réglé alors qu'il en reste.
  max-issues-per-linter: 0
  max-same-issues: 0
```

Sur un repo de taille raisonnable, il n'y a aucune raison de plafonner. Un linter qui ne montre pas tout est plus dangereux qu'un linter bruyant : on lui fait confiance à tort.

### La variante reviewdog

Il existe une seconde action, [reviewdog/action-golangci-lint](https://github.com/reviewdog/action-golangci-lint), qui poste les findings en commentaires de PR au lieu d'annotations. Tentant quand on utilise déjà [reviewdog](#du-feedback-directement-dans-la-pr) pour goimports. Ses défauts vont pourtant à l'envers de tout ce qui précède :

- `golangci_lint_version` et `reviewdog_version` valent `latest`, donc la version qui tourne change sans commit.
- `fail_level` vaut `none` et [le code de sortie de golangci-lint est ignoré](https://github.com/reviewdog/action-golangci-lint/blob/master/src/main.ts) dans le code de l'action : les sorties 0, 1 et 2 passent toutes. Le job reste donc **vert quels que soient les findings**.
- `filter_mode` vaut `added`, donc seules les lignes ajoutées sont remontées. Même famille de problème que `max-same-issues` : ce qu'on ne voit pas, on le croit corrigé.

Tout ça se règle (`fail_level: error`, `filter_mode: nofilter`, versions épinglées), mais il reste un plafond qu'on ne peut pas lever : sur une PR venant d'un fork, le `GITHUB_TOKEN` est en lecture seule, donc reviewdog [retombe sur les logging commands](https://github.com/reviewdog/reviewdog#graceful-degradation-for-pull-requests-from-forked-repositories), soit exactement les annotations que l'action officielle produit déjà. On garde donc l'officielle pour le gate et reviewdog là où il apporte vraiment autre chose : un diff applicable en un clic, ce que golangci-lint ne produit pas.

## Vulnérabilités des dépendances

[govulncheck](https://go.dev/blog/govulncheck) est l'outil officiel de la Go Team. Sa force : il ne signale une CVE que si le code **appelle réellement** la fonction vulnérable, pas juste parce que le module est dans l'arbre de dépendances. Beaucoup moins de faux positifs qu'un scanner générique.

```yaml title=".github/workflows/govulncheck.yml"
permissions:
  contents: read

jobs:
  govulncheck:
    runs-on: ubuntu-24.04
    steps:
      - uses: golang/govulncheck-action@032d45514ae346b1db93c04b0c90b841c370344f # v1.1.0
        with:
          go-version-file: go.mod
```

Il couvre aussi les vulnérabilités de la toolchain Go elle-même, pas seulement les libs tierces.

## Analyser son propre code avec CodeQL

govulncheck regarde les dépendances, CodeQL regarde le code du repo. Les 2 ne se recouvrent pas : un `log.Printf` qui recrache une valeur venue d'une requête HTTP n'est la CVE de personne et govulncheck n'a rien à en dire.

```yaml title=".github/workflows/codeql.yml"
on:
  push:
    branches: [main]
  pull_request:
    branches: [main]
  schedule:
    # Hebdomadaire : une requête publiée après le dernier push tourne quand même
    - cron: "27 4 * * 1"

permissions: {}

jobs:
  analyze:
    runs-on: ubuntu-24.04
    permissions:
      contents: read
      security-events: write
    steps:
      - uses: actions/checkout@3d3c42e5aac5ba805825da76410c181273ba90b1 # v7.0.1
        with:
          persist-credentials: false
      - uses: github/codeql-action/init@89a39a4e59826350b863aa6b6252a07ad50cf83e # v4.32.4
        with:
          languages: go
          build-mode: autobuild
          # Plus large que la suite par défaut et la même qu'en local
          queries: security-and-quality
      - uses: github/codeql-action/analyze@89a39a4e59826350b863aa6b6252a07ad50cf83e # v4.32.4
```

### Le faire tourner en local

Découvrir 12 alertes après le push, c'est 12 allers-retours de CI. La CLI tourne en local et la même suite de requêtes que la CI :

```sh
gh extension install github/gh-codeql

gh codeql database create /tmp/db --language=go --source-root=. --overwrite
gh codeql database analyze /tmp/db \
  --format=sarif-latest --output=/tmp/out.sarif \
  --download codeql/go-queries:codeql-suites/go-security-and-quality.qls
```

Le bundle fait dans le gigaoctet au premier appel. Le SARIF se lit mal à l'œil, `jq` suffit à en tirer l'essentiel :

```sh
jq -r '.runs[0].results[] | "\(.ruleId) \(.locations[0].physicalLocation.artifactLocation.uri):\(.locations[0].physicalLocation.region.startLine)"' /tmp/out.sarif
```

### Écrire un sanitizer que CodeQL reconnaît

Le piège coûte plusieurs itérations si on le découvre en CI. `go/log-injection` signale une valeur attaquable qui atteint un log, ici, sur un service qui gère des enregistrements DNS, un nom venu du corps d'une requête : un saut de ligne dedans forge une seconde entrée de log. La correction naturelle ressemble à ça et ne fait tomber aucune alerte.

```go
func String(s string) string {
    if !strings.ContainsAny(s, "\r\n") {
        return s   // chemin rapide : rien à nettoyer
    }
    return strings.ReplaceAll(strings.ReplaceAll(s, "\n", ""), "\r", "")
}
```

Le raccourci se lit comme une optimisation gratuite et le code est correct : une entrée sans `\r` ni `\n` ressort sans. Le dataflow de CodeQL ne sait pas prouver que ce garde suffit. Il voit un chemin où la valeur ressort telle quelle et garde l'alerte. C'est un faux positif de l'analyse, pas un défaut du code. Sans le `if`, les mêmes alertes tombent à 0 :

```go
func String(s string) string {
    return strings.ReplaceAll(strings.ReplaceAll(s, "\n", ""), "\r", "")
}
```

On perd le chemin rapide, ce qui pèse peu sur une chaîne aussi courte qu'un hostname. Pour que l'analyse reconnaisse un sanitizer, toutes ses branches doivent transformer la valeur, même quand la version avec raccourci est correcte.

## Du feedback directement dans la PR

Faire échouer un job, c'est bien. Dire quoi corriger et où, c'est mieux. [reviewdog](https://github.com/reviewdog/reviewdog) poste les problèmes en suggestions inline sur la PR, applicables en un clic. Rien de spécifique à Go là-dedans, il avale la sortie de n'importe quel linter et l'exemple ici est le workflow de formatage.

```yaml title=".github/workflows/go-format.yml"
permissions:
  contents: read
  pull-requests: write   # requis pour poster les suggestions

jobs:
  goimports:
    runs-on: ubuntu-24.04
    steps:
      - uses: actions/checkout@3d3c42e5aac5ba805825da76410c181273ba90b1 # v7.0.1
        with:
          persist-credentials: false
      - uses: actions/setup-go@b7ad1dad31e06c5925ef5d2fc7ad053ef454303e # v7.0.0
        with:
          go-version-file: go.mod
      - env:
          # renovate: datasource=go depName=golang.org/x/tools
          GOIMPORTS_VERSION: v0.48.0
        run: go install "golang.org/x/tools/cmd/goimports@${GOIMPORTS_VERSION}"
      - run: find . -name '*.go' -exec goimports -w {} +
      - uses: reviewdog/action-suggester@2558ba17e65a9039e73764a73009fc05fef28a46 # v1.24.3
        with:
          tool_name: goimports
```

Le job reformate le code, puis reviewdog compare avec ce qui a été poussé et propose le diff en commentaire. Même mécanique pour le Markdown avec `reviewdog/action-markdownlint` et `reporter: github-pr-review`. Sur une PR venant d'un fork, le `GITHUB_TOKEN` est en lecture seule : reviewdog ne peut pas poster les suggestions et retombe sur de simples annotations, sans diff applicable.

!!! warning "La résolution des conversations transforme un linter en gate"
    Activer `required_conversation_resolution` sur une branche protégée, alors que la CI fait tourner reviewdog en `reporter: github-pr-review`, veut dire que chaque remarque de linter ouvre un fil non résolu qui bloque le merge. Le check reste vert et la PR reste rouge, ce qui se diagnostique mal. C'est le comportement voulu, mais il faut le décider plutôt que le découvrir.

Le `go install ... @latest` qu'on écrit par réflexe est le même problème qu'un tag d'action : la version installée change sans commit et un compte upstream compromis livre directement dans le job. Le proxy Go vérifie bien le checksum, mais d'une version qu'on n'a pas choisie, d'où le pin en variable d'env que Renovate suit via le commentaire `# renovate:`.

## Releases pilotées par les commits

Une CI fiable débloque un cran d'automatisation de plus : faire du type de commit le déclencheur d'une release et laisser Renovate merger ses PR tout seul. La partie automerge (et le cooldown qui la rend sûre) est dans [l'article durcissement](hardening.md#automerger-derriere-un-cooldown) ; ce qui suit est le maillon d'après, propre au repo Go. Pour la même mécanique sans Go ni GoReleaser, avec CHANGELOG généré et comparaison à release-please, voir [Cocogitto](cocogitto.md).

### Faire du commit le déclencheur de version

Le chaînon manquant : relier le contenu d'une PR mergée à un numéro de version. Les commits conventionnels le permettent - `feat` → bump mineur, `fix` → bump patch. Renovate sait taguer ses commits par manager, ce qui suffit à décider du bump :

```json title="renovate.json"
{
  "packageRules": [
    {
      "matchManagers": ["gomod"],
      "matchUpdateTypes": ["major", "minor", "patch", "digest"],
      "semanticCommitType": "fix"
    },
    {
      "matchManagers": ["github-actions"],
      "semanticCommitType": "chore"
    }
  ]
}
```

| Update | Manager | Commit émis | Release |
|--------|---------|-------------|---------|
| `major` / `minor` / `patch` / `digest` | gomod | `fix(deps):` | version patch |
| tout | github-actions | `chore(deps):` | aucune |

Un bump de dépendance n'est pas une feature du binaire : en `feat(deps)`, chaque minor upstream mergé par Renovate produirait une version mineure et remplirait la section Features du CHANGELOG de « update dependency X ». En `fix(deps)` il sort quand même dans une release, en patch. L'exception, c'est une librairie importée par d'autres repos : remonter le minimum d'une dépendance dans leur `go.mod` justifie un minor et `minor` → `feat` s'y défend.

!!! note "Pourquoi les actions ne déclenchent pas de release"
    Un bump d'action CI ne change pas le binaire livré, il n'a donc aucune raison de produire une nouvelle version. On le garde en `chore` : mergé automatiquement, mais invisible pour le versioning. Un bump de module Go, lui, est en principe compilé dans l'artefact et justifie une release, à part les dépendances qui ne servent qu'aux tests.

### Taguer puis publier en un seul job

[`svu`](https://github.com/caarlos0/svu) lit les commits depuis le dernier tag et calcule le prochain `vX.Y.Z` ; un appel API pose le tag, GoReleaser enchaîne dans le même job. Le garde-fou est dans la comparaison : `svu next` renvoie **la version courante** quand rien ne justifie de release, donc `next == current` signifie « ne rien faire », sans release parasite sur un simple `docs:` ou `chore:`.

Le revers de cet ordre, c'est qu'un échec de GoReleaser laisse le tag derrière lui : il est déjà posé quand la release casse. Le run suivant voit alors ce tag comme version courante (`next == current`) et ne republie rien : le correctif est mergé et il ne se passe plus rien, sans erreur nulle part. Il faut supprimer le tag orphelin avant de relancer :

```sh
gh api -X DELETE repos/OWNER/REPO/git/refs/tags/vX.Y.Z
```

Le vérifier vaut le coup dès qu'une release échoue : un tag sans release attachée est le symptôme.

```yaml title=".github/workflows/release.yml"
on:
  push:
    branches: [main]
    tags: ['v*']   # échappatoire : un tag posé à la main publie aussi

permissions:
  contents: write

jobs:
  release:
    runs-on: ubuntu-24.04
    steps:
      - uses: actions/checkout@3d3c42e5aac5ba805825da76410c181273ba90b1 # v7.0.1
        with:
          fetch-depth: 0
          persist-credentials: false
      # setup-go d'abord : il sert à installer svu, puis à GoReleaser
      - uses: actions/setup-go@b7ad1dad31e06c5925ef5d2fc7ad053ef454303e # v7.0.0
        with:
          go-version-file: go.mod
          cache: false
      - id: tag
        if: github.ref_type == 'branch'
        env:
          GH_TOKEN: ${{ secrets.GITHUB_TOKEN }}
          # renovate: datasource=github-releases depName=caarlos0/svu
          SVU_VERSION: v3.4.4
        run: |
          set -euo pipefail
          GOBIN="${RUNNER_TEMP}/bin" go install "github.com/caarlos0/svu/v3@${SVU_VERSION}"
          svu="${RUNNER_TEMP}/bin/svu"

          current=$("$svu" current)
          next=$("$svu" next --v0)
          [ "$next" = "$current" ] && exit 0   # rien de releasable

          gh api "repos/${GITHUB_REPOSITORY}/git/refs" \
            -f "ref=refs/tags/${next}" -f "sha=${GITHUB_SHA}" --silent
          echo "new_tag=${next}" >> "$GITHUB_OUTPUT"
      - if: github.ref_type == 'tag' || steps.tag.outputs.new_tag != ''
        run: git fetch --tags --force
      # setup-go + GoReleaser, gardés par la même condition - voir l'article GoReleaser
```

`go install` passe par le proxy de modules Go, donc la version de svu est vérifiée contre la base de checksums. Le pin en variable d'env est suivi par Renovate via un `customManager` regex. Créer le tag par l'API plutôt qu'avec `git push` permet de garder `persist-credentials: false` sur le checkout.

### Installer svu sur la PR

svu a sa propre directive `go` et la v3.4.4 exige `go >= 1.27.3`. De son côté, `setup-go` installe la version écrite dans le `go.mod` du projet (`go 1.27.0` donne 1.27.0 pile, `go 1.27` la dernière 1.27.x) et exporte `GOTOOLCHAIN=local` pour les steps suivants. Cette variable interdit à `go install` de télécharger une toolchain plus récente. Un projet resté en `go 1.27.0` voit donc l'installation de svu échouer :

```text
go: github.com/caarlos0/svu/v3@v3.4.4: github.com/caarlos0/svu/v3@v3.4.4 requires go >= 1.27.3 (running go 1.27.0; GOTOOLCHAIN=local)
```

La PR Renovate qui monte svu passe pourtant au vert, puisque le workflow de release ne tourne qu'après le merge sur `main`. Elle s'automerge en `chore:` sans rien publier. Le premier `fix:` qui suit ne sort pas, sa release casse sur cette installation. Le job `test` installe donc svu à la version lue dans `release.yml`, avec la toolchain du module :

```yaml title=".github/workflows/ci.yml"
      - name: Check svu installs with this toolchain
        run: |
          set -euo pipefail
          SVU_VERSION=$(sed -n 's/^ *SVU_VERSION: *//p' .github/workflows/release.yml)
          test -n "$SVU_VERSION"
          GOBIN="${RUNNER_TEMP}/bin" go install "github.com/caarlos0/svu/v3@${SVU_VERSION}"
```

La directive `go` qui a provoqué l'échec n'avait jamais bougé, parce que Renovate ne la met pas à jour sans `rangeStrategy: bump`. La règle qui la débloque est dans l'article sur [Renovate et les modules Go](renovate-gomod.md).

!!! warning "`perf:` ne déclenche pas de release"
    svu applique la spec Conventional Commits à la lettre : seuls `fix` (patch) et `feat` (mineur) sont normatifs. Un `perf:` seul ne sort donc aucune version et sa config ne permet pas d'ajouter des mots-clés. Si un gain de perf doit être livré tout de suite, il se type `fix:`. Le flag `--v0` évite au passage qu'un breaking change fasse sauter un projet en `0.x` directement en `v1.0.0`.

Pourquoi tout dans un seul job, plutôt qu'un workflow qui tague et un autre qui publie sur le tag ? Parce qu'un tag poussé avec le `GITHUB_TOKEN` par défaut **ne re-déclenche pas** de workflow, un garde-fou anti-boucle de GitHub. Séparer les 2 imposerait un PAT dédié juste pour ré-armer le second workflow. En enchaînant calcul-du-tag et publication dans le même run, on s'en passe. La double condition (`ref_type == 'tag'` ou nouveau tag calculé) préserve l'échappatoire manuelle : un `v*` poussé à la main court-circuite le calcul et publie directement.

Renovate merge un `minor` de dépendance, la CI passe, une version patch sort et est publiée, sans qu'une main touche à un tag.

### Pourquoi pas une action toute faite

Le réflexe est d'utiliser `mathieudutour/github-tag-action`, la plus répandue pour ça. Elle a longtemps été à l'abandon (aucune release de mars 2024 à septembre 2026, `using: node20`), et la v7 repasse sur `node24`. Le projet est donc de nouveau vivant, mais on garde svu : un CLI qui ne fait que le calcul, sans runtime node. Épingler par SHA protège d'un tag repointé, pas d'un projet qui dort.

Les remplaçantes évidentes ne tiennent pas l'examen :

- `anothrNick/github-tag-action` ne fait pas de conventional commits : elle cherche des hashtags `#major`/`#minor`/`#patch`. Détourner ses tokens donne un match de sous-chaîne où « prefix » déclenche un patch
- `TriPSs/conventional-changelog-action` fonctionne mais écrit un `CHANGELOG.md` par défaut, ce qui salit l'arbre que GoReleaser va lire
- `release-please` et consorts imposent un modèle de release PR, soit exactement le clic humain que l'automerge cherche à supprimer

On a donc choisi un CLI maintenu qui ne fait que le calcul, plus un appel API. Sur un chemin de release qui détient `contents: write`, la maintenance de la dépendance compte autant que ses fonctionnalités.

## Ce qu'on retient

Ce qui fait la différence entre une CI Go qui marche et une CI Go qu'on laisse tourner sans y penser :

- `go test -race` et build sur les 3 OS, version de Go lue dans le `go.mod`
- `go mod verify` avant de compiler
- golangci-lint épinglé, exclusions justifiées, `max-same-issues: 0` pour ne rien masquer
- gocritic sur le tag `performance`, avec un `sizeThreshold` qui vise les objets d'API
- govulncheck pour les CVE réellement atteignables, CodeQL pour le code du repo, lancé en local avant de pousser
- reviewdog pour un feedback actionnable en PR et aucun outil installé en `@latest` (hors action govulncheck)
- release calculée par svu depuis les commits conventionnels, dans le même job que GoReleaser
- le [socle de durcissement](hardening.md) commun à tous les workflows, par-dessus le reste

!!! tip "Et après la CI ?"
    Une fois la CI verte et un tag posé, à la main ou [calculé par la CI](#taguer-puis-publier-en-un-seul-job), c'est [GoReleaser](goreleaser.md) qui prend le relais : binaires multi-arch, images OCI, signatures cosign, publication Homebrew.
