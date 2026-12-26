# Guide d'utilisation et limites

## Inventaire

CSV UTF-8 : asset_id,hostname,environment,owner,status. L'asset_id est la clé stable ; l'ordre de lignes n'a pas d'importance. Les doublons sont une erreur, les valeurs sont nettoyées des espaces externes et comparées textuellement. Les retraits signalent l'absence dans le nouvel inventaire, pas une preuve de mise hors service. Vérifier la source et le périmètre avant action.

## SLA

CSV UTF-8 : incident_id,priority,opened_at,resolved_at. Les timestamps doivent contenir un fuseau horaire. Les cibles fictives sont P1 4h, P2 8h, P3 24h, P4 72h. Le calcul utilise les heures calendaires sans suspension. Un ticket ouvert après la date de référence est exclu ; un ticket résolu ultérieurement est considéré ouvert à cette date. La conformité SLA concerne uniquement les incidents résolus et MTTR représente ici la moyenne de leurs durées de résolution. Une absence de données est représentée par null, pas par zéro. Adapter calendriers, périmètres et cibles aux contrats réels.

## Disponibilité HTTP

Un GET est effectué uniquement sur chaque URL donnée. Une réponse HTTP 2xx est considérée disponible au niveau HTTP ; elle ne permet pas de confirmer la disponibilité métier. Les redirections ne sont pas suivies et les corps ne sont pas stockés. Le délai mesure l'établissement et la réception des en-têtes ; le timeout de socket n'est pas une échéance globale stricte, notamment pour DNS. Les vérifications sont séquentielles, maximum 30 URL par lot. Les URL HTTPS peuvent résoudre vers des réseaux internes ; ne jamais utiliser une configuration non fiable ou exposer cette commande comme un service web public. Ne fournir que des URL dont l'accès est autorisé.

## Disque

Mesure de capacité locale via la bibliothèque standard ; ce n'est pas une analyse SAN, de performance ou d'IOPS. Les seuils 20 % / 10 % sont des hypothèses de démonstration.

## Codes retour

- 0 : commande exécutée ; contrôles selon les résultats JSON.
- 1 : endpoint indisponible ou disque critique.
- 2 : erreur d'entrée ou d'exécution.

Aucune correction automatique. Les scripts ne nécessitent aucune bibliothèque tierce ni privilège administrateur.
