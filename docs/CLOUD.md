# Production dans le cloud

Dépôt public `AxelLovet/failsafe-cutaway-studio`, workflow `produce`, sans aucun ordinateur personnel : autant de productions par jour que la cadence. Un contrôle a lieu toutes les 30 min, car GitHub peut retarder ou sauter un déclenchement ; une production n'est jamais lancée deux fois.

```
author (1 machine)  sujet, scénario, scènes, brouillon critiqué   -> état dans Git, mémoire en cache
render (10 machines) images du film final, 720p remonté en 1080p
finish (1 machine)  montage, 15 mesures, dossier ready/           -> artefact « short-… », 14 jours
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
- L'IA passe par le jeton d'abonnement Claude, jamais par une clé d'API facturée. Les crédits d'utilisation du compte Claude doivent rester **désactivés** : quota atteint, la production est reportée et retentée au contrôle suivant.
- Plafond propre : 90 appels d'agent par 24 h (`config/cloud.json`).

## Secrets
`CLAUDE_CODE_OAUTH_TOKEN` est un secret chiffré de l'environnement GitHub `production`. Seule l'étape d'écriture le reçoit ; Blender, qui exécute du code écrit par un agent, ne le voit jamais. Un agent n'a jamais à la fois le web et les fichiers. Validité : un an (`claude setup-token` pour le renouveler).

## Réveil
Les horaires de GitHub se sont révélés peu fiables (aucun déclenchement en 3 h le 27.12.2026). Le workflow `battement` attend 30 min sur le minuteur de l'environnement `attente`, sans occuper de machine, réveille production et publication, puis se relance. L'horaire GitHub ne sert qu'à le ranimer.

## Publication (`studio/publish.py`)
`ready` -> envoi privé (`uploaded`) -> traitement YouTube terminé -> public (`published`), avec la bonne chaîne vérifiée à chaque passage. Chaque étape est enregistrée dans Git avant la suivante ; une étiquette cachée permet de reconnaître une vidéo déjà envoyée si nos notes sont perdues. Réglages : `config/publishing.json` (activée, 4 films d'avance au plus).

**Cadence automatique** (règle du propriétaire, 28.12.2026 ; état dans `productions/.pace.json`) : 4 par jour. Après 48 h avec au moins 7 vidéos publiées et aucun échec récent : 5. À 5, retour à 4 si le studio échoue 3 fois en 24 h, si une alerte est ouverte ou s'il sort moins de 8 vidéos en 48 h. À 4, mêmes pannes : 3. Pas de nouvelle montée après une descente sans décision du propriétaire.

- Panne réseau : l'envoi reprend où il s'était arrêté. Quota YouTube atteint : reporté sans bruit. Vidéo refusée : laissée de côté, la suivante passe.
- Notifications : ticket GitHub « Vidéos publiées » (lien à chaque publication) et « Alertes du studio » (connexion perdue tout de suite ; autre panne après 3 échecs ; aucun film depuis 48 h).
- Statistiques officielles une fois par jour, gardées hors du dépôt public, résumées aux agents à partir de 3 films ayant 200 vues.

## Commandes
- **Tout suspendre ou reprendre :** Actions > « Suspendre ou reprendre » > Run workflow. Annule aussi la production en cours.
- Produire tout de suite : Actions > produce > Run workflow.
- Voir un résultat : `productions/<id>/preview.jpg`, et le film dans les artefacts du passage (14 jours).
- Après une panne : rien à faire.
- Reconnecter YouTube : `connecter-youtube.cmd`, puis coller le secret `YOUTUBE_OAUTH`.
