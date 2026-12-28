# Python Tools | Redha Ferdi

<!-- pinkred:identity:start -->
**pinkred Python Automation Lab — Redha Ferdi**

*Automatisation IT · Exploitation, supervision et reporting*
<!-- pinkred:identity:end -->

Automatisation IT • Data quality • Reporting opérationnel • Supervision

Une boîte à outils Python indépendante des projets Cloud, VMware, SOC et interopérabilité de mon portfolio. Elle est conçue pour illustrer des tâches transverses du BUILD & RUN : comparer des inventaires, mesurer des SLA, vérifier des services explicitement autorisés et contrôler la capacité disque locale.

## Commandes

Python 3.10+ ; aucune dépendance externe.

| Commande | Fonction |
|---|---|
| `inventory` | Détecter les nouveaux actifs, retraits et changements entre deux inventaires CSV |
| `sla` | Calculer des indicateurs par priorité, dépassements de cible et MTTR |
| `health` | Vérifier les URL explicitement listées, avec timeout et TLS vérifié |
| `disk` | Relever la capacité disque du chemin local demandé |

```bash
python -m ittools inventory examples/inventory-before.csv examples/inventory-after.csv
python -m ittools sla examples/incidents.csv --as-of 2026-01-15T12:00:00Z
python -m ittools disk .
python -m unittest discover -s tests -v
```

L'option `--output` (disponible après le sous-ordre) sauvegarde un résultat JSON sans écraser un fichier existant. Les exemples sont fictifs et reproductibles :

```bash
python -m ittools inventory examples/inventory-before.csv examples/inventory-after.csv --output inventory.json
```

## Vérification de service en laboratoire

Dans deux terminaux, lancer un serveur HTTP local de démonstration puis le vérificateur :

```bash
python -m http.server 8765 --bind 127.0.0.1 --directory examples
# Autre terminal :
python -m ittools health examples/endpoints-local.json
```

Le vérificateur ne découvre aucun actif, ne fait pas de scan réseau, ne suit pas les redirections et ne contourne pas TLS. Les URL doivent correspondre à des services dont vous êtes autorisé à vérifier la disponibilité. HTTP est limité à localhost/loopback ; les autres URL doivent être HTTPS. Aucun jeton ni secret ne doit être placé dans les URL.

## Données

Les fichiers exemples sont entièrement fictifs. L'objectif est de montrer des outils de démonstration, pas de revendiquer leur utilisation chez un ancien employeur. Ne pas publier des inventaires ou exports réels ; les fichiers générés peuvent être sensibles.

Voir le [guide](docs/usage.md) pour les schémas de fichiers, hypothèses et limites. Tests automatiques GitHub Actions inclus.

<!-- pinkred:signature:start -->
Projet personnel de démonstration technique, développé dans le cadre de ma veille technologique et de ma démarche d'amélioration continue. Les scénarios sont documentés et validés dans un environnement de laboratoire contrôlé.

La validation porte exclusivement sur les scénarios explicitement testés ; les limites, prérequis et éléments non testés restent indiqués dans la documentation.

**Redha Ferdi — Infrastructure & Operations / IT Architecture / Cybersecurity**

**Redha Ferdi | pinkred**
<!-- pinkred:signature:end -->
