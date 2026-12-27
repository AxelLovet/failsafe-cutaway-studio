# Production dans le cloud

Dépôt public `AxelLovet/failsafe-cutaway-studio`, workflow `produce` : 06:17, 14:17 et 22:17 UTC, sans aucun ordinateur personnel.

```
author (1 machine)  sujet, scénario, scènes, brouillon critiqué   -> état dans Git, mémoire en cache
render (10 machines) images du film final, 720p remonté en 1080p
finish (1 machine)  montage, 15 mesures, dossier ready/           -> artefact « short-… », 4 jours
```

## Choix (décembre 2026)
| Solution | Verdict |
|---|---|
| **GitHub Actions, dépôt public** | Retenu : 4 cœurs, 16 Go, 20 machines en parallèle, gratuit. Usage jugé excessif : GitHub peut restreindre le compte |
| GitHub Actions, dépôt privé | Environ 2 000 min par mois : insuffisant |
| Google Cloud Run Jobs | Compte de facturation obligatoire ; quota gratuit de quelques épisodes par mois |
| Oracle Always Free | 2 cœurs ARM depuis juin 2026 ; pas de Blender officiel pour ARM Linux |
| Tâches cloud Claude | Bonnes pour l'écriture, pas pour des heures de rendu |

## 0 CHF
- Les machines standard ne sont gratuites que pour un dépôt public : le workflow **refuse de démarrer si le dépôt devient privé**.
- L'IA passe par le jeton d'abonnement Claude, jamais par une clé d'API facturée. Les crédits d'utilisation du compte Claude doivent rester **désactivés** : quota atteint, la production est reportée au passage suivant.
- Plafond propre : 90 appels d'agent par 24 h (`config/cloud.json`).

## Secrets
`CLAUDE_CODE_OAUTH_TOKEN` est un secret chiffré de l'environnement GitHub `production`. Seule l'étape d'écriture le reçoit ; Blender, qui exécute du code écrit par un agent, ne le voit jamais. Un agent n'a jamais à la fois le web et les fichiers. Validité : un an (`claude setup-token` pour le renouveler).

## Commandes
- Lancer maintenant : onglet Actions > produce > Run workflow.
- Voir un résultat : `productions/<id>/preview.jpg`, et le film dans les artefacts du passage.
- Suspendre : Actions > produce > Disable workflow.
- Après une panne : rien à faire, le passage suivant reprend l'épisode.
