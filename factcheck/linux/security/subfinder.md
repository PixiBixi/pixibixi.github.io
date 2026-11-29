---
article: docs/linux/security/subfinder.md
checked: '2026-11-29'
commit: 663ef785e34ec70574b5fe672fdf73d650e99ee6
sources:
- repo: subfinder
  path: pkg/resolve/resolve.go
  lines: 12, 93-107, 203
  ref: v2.17.0
  commit: c97f25802892093060f0fc424bfc3f39e273693a
- repo: subfinder
  path: pkg/passive/sources.go
  lines: 75-131, 252-300
  ref: v2.17.0
  commit: c97f25802892093060f0fc424bfc3f39e273693a
unpinned: 4
---

# docs/linux/security/subfinder.md

Version testée : subfinder v2.17.0 (dernier tag, `git tag --sort=-creatordate` : v2.17.0, v2.16.0...), identique à la version du front matter `tested_with`. Aucune release postérieure à l'article, la passe fraîcheur ne remonte rien.

Aucun écart trouvé. Seule une remarque de portée mineure.

| Severity | Line | Article | Actual |
|---|---|---|---|
| IMPRECISE | docs/linux/security/subfinder.md:89 | "subfinder interroge 3 sous-domaines aléatoires du domaine et note les IP qui répondent" | Vrai sur un domaine wildcard (le cas décrit). Sur un domaine sans wildcard la boucle s'arrête au premier échec : `if len(hosts) == 0 { return fmt.Errorf("%s is not a wildcard domain", domain) }` (`pkg/resolve/resolve.go:99-101 @ v2.17.0`), donc 1 requête et non 3. Lecture sans conséquence pour le lecteur. |

## Revendications vérifiées (sans écart)

- "une cinquantaine de sources" : `subfinder -ls` affiche `[INF] Current list of available sources. [54]`, 54 entrées dans `AllSources` (`pkg/passive/sources.go:75-131 @ v2.17.0`).
- Sortie `-ls` citée dans l'article : les 3 lignes `[INF]` sont identiques à la sortie réelle (exécutée).
- Install `go install .../subfinder/v2/cmd/subfinder@latest` : module `github.com/projectdiscovery/subfinder/v2` à la racine, `cmd/subfinder/main.go` existe. `brew install subfinder` : `brew info` donne stable 2.17.0.
- `-silent` : `flagSet.BoolVar(&options.Silent, "silent", false, "show only subdomains in output")`.
- `-dL` + `-oD` : `"directory to write output (-dL only)"`, fichier `out/jdelgado.fr.txt` créé (exécuté).
- `-oJ` JSONL + `-cs` : `"include all sources in the output (-json only)"`, sortie exécutée : `{"host":"files.jdelgado.fr","input":"jdelgado.fr","sources":["crtsh"]}`.
- `-s` / `-es` : `selectSources` filtre par nom, `delete(sources, sourceName)` ; `crtsh`, `certspotter`, `alienvault` existent.
- `-all` : `"use all sources for enumeration (slow)"`, sinon seules les sources `IsDefault()` sont gardées (40 sur 54 en `-ls -oJ`).
- `-recursive` : `"use only sources that can handle subdomains recursively rather than both..."`.
- `-m` / `-f` / `-match-regex` / `-filter-regex` : déclarés, `-m`/`-f` en `FileNormalizedStringSliceOptions` (liste ou fichier).
- `-rl` : `"maximum number of http requests to send per second (global)"`.
- Sources à clé (Shodan, Censys, SecurityTrails, Chaos, GitHub) : toutes `KeyRequirement() == RequiredKey` ; 37 sources sur 54 portent `*`. Sans clé, `PickRandom` renvoie la valeur zéro, la source est `stats.Skipped = true` et ne fait aucune requête.
- `provider-config.yaml` créé au premier lancement : `if exists := fileutil.FileExists(defaultProviderConfigLocation); !exists { createProviderConfigYAML(...) }` (`options.go:169-170`). Chemins : `os.UserConfigDir` donc `~/.config/subfinder` sous Linux (hors `XDG_CONFIG_HOME`) et `~/Library/Application Support/subfinder` sous macOS (vérifié sur la machine). Format liste de clés par source : correct.
- Plusieurs clés : `PickRandom` (`rand.Intn(length)`) appelé une fois par `Run`, donc par domaine ; GitHub utilise un `TokenManager` avec commentaire `Tokens.Get hands the pool out round robin`. Affirmation exacte.
- `-pc` et `SUBFINDER_PROVIDER_CONFIG` : `envutil.GetEnvOrDefault("SUBFINDER_PROVIDER_CONFIG", ...)` et flag `-pc`.
- `-active` alias `-nW` : `flagSet.BoolVarP(&options.RemoveWildcard, "active", "nW", false, "display active subdomains only")`. `-oI` : `host,ip,source` (`writePlainHostIP`, `outputter.go:89-100`), conforme aux 3 lignes d'exemple (exécuté, format identique).
- Wildcard : `maxWildcardChecks = 3`, IP collectées dans `wildcardIPs`, `if _, ok := r.wildcardIPs[host]; ok { skip = true }` pour chaque IP du résultat. Conforme à "résout vers l'une de ces IP est écarté".
- Résultat chiffré : `*.jdelgado.fr` wildcard confirmé (`dig +short random12345xyz.jdelgado.fr` renvoie 51.38.34.75). Passif : 55 sous-domaines aujourd'hui (54 dans l'article, dérive normale des sources). Actif : 3 sous-domaines (wiki, rules, tickler), tous GitHub Pages 185.199.x.153, comme dans l'article.
- "`-active` ne fait que du DNS" : `r.DNSClient.Lookup(task.Host)` seul, pas de requête HTTP vers la cible.
- Mention `~` (clé optionnelle) du `-ls` : présente dans la sortie réelle.

## Tests

- `subfinder -version`, `-ls`, `-h` en local (v2.17.0) : sorties conformes à l'article.
- `subfinder -d jdelgado.fr -silent` : 55 lignes.
- `subfinder -d jdelgado.fr -silent -active -oI` : 3 lignes `host,ip,source` (wiki, rules, tickler), cohérent avec le paragraphe wildcard.
- `subfinder -d jdelgado.fr -oJ -cs -s crtsh,certspotter -silent` : JSONL avec champ `sources`.
- `subfinder -dL d.txt -oD out -s crtsh -silent` : crée `out/jdelgado.fr.txt`.
- `dig +short random12345xyz.jdelgado.fr` : résout (wildcard).
- Lecture du code `v2.17.0` (SHA ci-dessus) pour options, résolution wildcard, sélection des sources, clés. Fraîcheur : pas de tag après v2.17.0.
- Non vérifié : `brew install` réel et `go install` réel (seulement `brew info` et `go.mod`).

Tally: claims=24 ERROR=0 OUTDATED=0 IMPRECISE=1
