# Production autonome (`python -m studio.auto`)

```
sujet -> scénario + preuves -> vérificateur -> voix et repères -> scènes 3D -> images d'essai <-> critique
      -> film brouillon <-> mesures + critique -> film final -> mesures -> dossier ready/
```

| Étape | Qui décide | Contrôle par programme |
|---|---|---|
| Sujet | agent, recherche web | comparé à tous les épisodes, publiés ou refusés |
| Scénario | agent, recherche web | longueur, structure, chiffres reliés à une source ; **chaque citation est cherchée dans la page téléchargée** |
| Vérification | second agent, sans accès au web | juge chaque phrase sur les passages réels |
| Voix, sons | programme | la voix doit être comprise par la reconnaissance vocale ; événements calés sur les mots |
| Scènes | agent | `guard.py` n'autorise que la géométrie : ni fichier, ni réseau, ni processus |
| Critique | agent qui ne voit pas le code | aucun défaut bloquant accepté ; nombre de tours limité, sinon sujet refusé |
| Film | programme | 15 mesures bloquantes |

- **Agents :** `studio/llm.py`, par la ligne de commande officielle de Codex, puis de Claude si elle est installée et connectée. Réponses en cache : une reprise ne consomme pas de quota deux fois. Quota épuisé : attente jusqu'à l'heure annoncée (8 h au plus), puis reprise. Mesuré : environ 45 min et 14 appels par épisode.
- **Mémoire :** `productions/<id>/status.json`, dans Git : `working`, `ready`, `rejected` (avec la raison), `published`.
- **Reprise :** après trois échecs techniques, l'épisode est abandonné et un autre sujet est choisi ; après trois sujets refusés, la commande s'arrête avec une erreur.
- **Codes de sortie :** 0 prêt, 1 échec, 2 déjà en cours, 3 arrêt demandé, 4 connexion ou quota manquant.
- **Réglages :** `config/studio.json`, sections `llm` et `auto`.
- **Place disque :** les images d'un épisode automatique sont supprimées une fois le dossier `ready` complet.
