# Failsafe Studio

Studio autonome de vidéos verticales 3D (chaîne Failsafe Cutaway).

## Une seule commande

```powershell
.\produire.cmd
```
De l'idée au Short prêt à publier, dans `C:\Users\axel\MediaStudio\output\<id>\ready` (`video.mp4`, `captions.srt`, `cover.jpg`, `metadata.json`). **Rien n'est publié.** Après une panne ou un arrêt, relancer la même commande reprend l'épisode en cours. Options : `--count 3`, `--topic "sujet"`, `--status`. Fonctionnement : [docs/AUTONOMIE.md](docs/AUTONOMIE.md).

## Outils séparés

| Commande (depuis ce dossier) | Effet |
|---|---|
| `C:\Users\axel\MediaStudio\venv\Scripts\python -m studio.dashboard` | Supervision : http://127.0.0.1:8787 |
| `... -m studio.pipeline elevator --draft` | Animatique complète, environ 6 min |
| `... -m studio.pipeline elevator` | Version finale 1080x1920 ; relancer la même commande reprend où elle s'était arrêtée |
| `... -m studio.stills elevator hook,otis 35` | Planche de quatre images par plan |
| `... -m pytest tests` | Tests |

Vidéos : `C:\Users\axel\MediaStudio\output`. Voir [architecture](docs/ARCHITECTURE.md), [direction artistique](docs/ART_DIRECTION.md).

**Épisode écrit à la main :** créer `productions/<id>/` sur le modèle de `elevator` (`production.json`, `events.py`, `scenes.py`, `publishing.json`), à la main ou avec les agents de `.claude/agents/`.

Rien ne démarre avec Windows, rien n'est publié, aucun service payant n'est utilisé. L'écriture passe par l'abonnement Codex (ChatGPT) déjà connecté, dans la limite de son quota.
