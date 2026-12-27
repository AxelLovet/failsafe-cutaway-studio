# Architecture

```
production.json (script, affirmations sourcées) + events.py + scenes.py
   facts -> timeline -> sound (par langue) -> render (par plan) -> edit (par langue) -> qc -> package
                                                    |
                          SQLite (tâches, exécutions, contrôles, décisions, défauts) -> tableau de bord
```

- **Code** dans ce dossier (Git). **Données lourdes** dans `C:/Users/axel/MediaStudio` : outils, modèles, images, vidéos, base. Séparé pour ne pas remplir OneDrive.
- **Programmes** pour tout ce qui doit être exact et reproductible ; **agents Claude** (`.claude/agents/`) pour chercher, vérifier, écrire, construire et critiquer. Les agents Claude ne tournent que dans une session Claude Code ; la production sans surveillance passe par `studio.auto` ([AUTONOMIE.md](AUTONOMIE.md)).
- **Reprise :** chaque étape est identifiée par l'empreinte de ses entrées. Une étape terminée n'est pas refaite ; un rendu reprend à l'image manquante ; modifier un plan ne refait que ce plan.
- **Images figées :** un contexte GPU bloqué renvoie sans erreur la même image. Détection dans Blender (taille), puis dans le parent (pixels), suppression et reprise. Un rendu sans nouvelle image pendant 60 s est tué et relancé.
- **Son et image** lisent les mêmes instants dans `events.py` : ils ne peuvent pas se décaler.
- **Contrôle qualité bloquant :** un film dont une mesure échoue n'est jamais mis en paquet.
- **Arrêt général :** fichier `STOP.flag`. Vérifié avant chaque étape, chaque seconde pendant un processus enfant, et à chaque image dans Blender. Fonctionne même si le tableau de bord est fermé.
- **Aucune publication** n'est programmée dans le code. Le dernier état possible est « en attente de votre accord ».

## Choix comparés

| Besoin | Retenu | Écarté | Raison |
|---|---|---|---|
| Image | Blender 5.2 LTS, EEVEE | Cycles | Mesuré ici sur une scène test 1080x1920 : 2,7 s contre 24 à 27 s par image |
| Image | 3D procédurale | Diffusion vidéo locale (ComfyUI) | Pas de carte NVIDIA, 15 Go de RAM partagés ; cohérence des personnages et droits plus simples en 3D. Non testé |
| Montage | FFmpeg piloté en Python | Remotion | Aucun navigateur à lancer ; Remotion demande une licence payante au-delà d'une petite structure (à revérifier si besoin) |
| Orchestration | SQLite et Python | CrewAI, LangGraph, n8n | Un seul poste, sept étapes : un cadriciel ajouterait des dépendances sans gain |
| Voix | Kokoro (Apache 2.0) | Chatterbox, XTTS | Tourne sur processeur ; licence claire. Voix française unique, notée B- par ses auteurs |
| Vérification voix | faster-whisper | | Reconnaît le mix final, donc mesure ce que l'auditeur entend |
| Générateurs « tout-en-un » | | MoneyPrinterTurbo, ShortGPT | Montage d'images de stock : contraire à l'exigence artistique |

Les écartés l'ont été sur documentation et connaissances générales, pas après essai, sauf Cycles.

## Licences
Blender (GPL, n'affecte pas les images produites), FFmpeg (GPL, utilisé comme programme), Kokoro (Apache 2.0 ; voix française entraînée sur SIWIS, CC BY 4.0, à créditer), faster-whisper (MIT), Archivo Black (OFL, incluse). Sons et musique : synthétisés par `studio/audio.py`.
