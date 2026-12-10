# Histoires Oubliées — mode d'emploi de la fabrication et de la publication

Chaîne de Florimond : une histoire vraie et surprenante par jour, racontée en dessin animé 2D, environ 1 min 05,
publiée à **18:30 Europe/Paris** sur TikTok, Instagram et YouTube Shorts via le connecteur **vidIQ**.
Ce fichier est la source de vérité. Tout est en français.

## 0. Identité et comptes

| Élément | Valeur |
| --- | --- |
| Nom | Histoires Oubliées |
| TikTok (vidIQ `platformAccountId`) | `_000AbUecK1RH8sLp7awBcaD9Ws-3HchwoWH` — compte **personnel**, ne jamais le changer |
| Instagram @histoireoubliees | `40975538348727473` |
| YouTube @histoiresoublieesracontees | `UCXnoy5Xn-n0GNG_SY6gX3tQ` |
| Voix (ElevenLabs) | Justin Doré, voice id `3BZLNrQEzQVYs6kPOW4S`, modèle `eleven_v4`, **`generations_count: 1`** (jamais 2) |
| Images (ElevenLabs) | modèle `gpt-image-2.5-sunburst`, **`generations_count: 1`** ; sortie 1280x720 (16:9), le moteur recadre en vertical |
| Réglages TikTok choisis par Florimond | `privacyLevel: PUBLIC_TO_EVERYONE`, `allowComment: true`, `musicUsageConfirmed: true`, `isAiGenerated: true` |
| YouTube | `privacyStatus: public`, `categoryId: 27`, titre ≤ 100 caractères finissant par ` #shorts` |
| Hébergement des vidéos | `histoires-oubliees/videos/<date>_<slug>.mp4` dans ce dépôt public, lien raw `https://raw.githubusercontent.com/veyrierflorimond-hash/webora-reels/main/histoires-oubliees/videos/<fichier>` |

Règle absolue : **rien n'est publié sans le « ok » de Florimond dans la session.** On prépare les brouillons vidIQ,
on les lui montre, on attend sa réponse. Sa réponse peut couvrir toute la semaine en une fois (« ok pour tout »,
« ok sauf la 3 »).

## 1. Démarrage de la session

1. Cloner le dépôt (`git clone --depth 1`), lire ce fichier en entier, `sujets.md` et `history.json`.
2. Crédits ElevenLabs : `account_get_usage` → reste = `character_limit − character_count`. Une vidéo coûte environ
   **2 600 crédits**. Garder **au moins 4 000 crédits** de côté pour les réels Webora. Si le reste ne couvre pas toutes
   les vidéos demandées, faire seulement celles qui rentrent et le dire à Florimond (avec la date de renouvellement).
3. vidIQ : `vidiq_social_account_list` → vérifier que les 3 comptes ont `canPublish: true`. Sinon, préparer quand même
   les vidéos et demander à Florimond de reconnecter le compte (proposer `vidiq_social_account_connect` /
   `vidiq_connect_youtube_channel`).
4. Dates à couvrir : celles données par la tâche (par défaut, les 7 jours du lundi au dimanche suivants). Sauter toute
   date qui a déjà une entrée `scheduled` dans `history.json`.

## 2. Choisir le sujet

- Prendre le prochain sujet de `sujets.md` absent de `history.json`. Alterner les types (Destin / Mystère / L'enfer de…) :
  jamais deux fois le même type deux jours de suite si possible.
- **Vérifier les faits** avec 2 ou 3 recherches web (WebSearch / WebFetch) avant d'écrire : dates, noms, chiffres,
  déroulé. Ne garder que ce qui est solide. Si un détail est une légende ou contesté, ne pas l'affirmer (ou dire
  « selon la légende »). Si le sujet est trop flou, passer au suivant.
- Pas de sujet morbide/gore, pas de crime détaillé, pas de personne vivante peu connue, pas de sujet politique actuel.

## 3. Écrire le script

- 10 à 12 **scènes**. Chaque scène = 1 ou 2 phrases courtes = le texte exact dit pendant cette scène (environ 4 à 7 s).
- Total **180 à 210 mots** pour arriver à **62 à 75 secondes** (il faut plus de 60 s pour la monétisation TikTok).
- Scène 1 = l'accroche choc (reprendre ou améliorer celle de `sujets.md`). Puis contexte, 3 ou 4 rebondissements,
  la fin surprenante, et une dernière scène = une question au spectateur (« Et toi, tu aurais fait quoi ? »).
- Phrases parlées, simples, au présent de narration, tutoiement du spectateur à la fin. Aucun chiffre inventé.
- Pas de titre affiché dans la vidéo (choix de Florimond, 10/12/2026) : l'accroche passe par la voix et les
  sous-titres. Le titre en 2 lignes reste noté dans le script (utile pour la description), sans `show_title`.
- Écrire le script dans `histoires-oubliees/scripts/<date>_<slug>.md` (scènes numérotées + sources consultées).

## 4. Générer la voix (une génération par scène)

1. `creative_create_flow` nommé `HO <date> <slug>` ; passer ce `flow_id` à toutes les générations de cette vidéo.
2. Pour chaque scène : `creative_generate_speech` avec `flow_id`, `voice_id: "3BZLNrQEzQVYs6kPOW4S"`,
   `model_id: "eleven_v4"`, `generations_count: 1`, `prompt` = `"[ton captivant, un peu plus rythmé] "` + texte de la
   scène. On peut ajouter un tag de jeu au milieu (`[malicieux]`, `[rythme rapide]`, `[mystérieux]`, `[complice]`) ;
   les tags entre crochets ne sont pas prononcés. Ne jamais relancer une génération pour « réessayer » sans raison.
3. Attendre ~40 s, puis `creative_get_generations` (4 ids max par appel) → `preview_url` du mp3 (ou `full_res_url`).
   Télécharger : `curl -sS -o work/<date>/v01.mp3 "<url>"` (le domaine elevenlabsusercontent.com est autorisé).
4. Contrôle : `ffprobe` la durée de chaque scène. Attendu ≈ nombre de caractères / 15 secondes. Si une scène fait moins
   de la moitié ou plus de 1,7 fois l'attendu, la régénérer **une** fois.
5. Horodatage des mots (sous-titres calés sur la voix) : pour chaque scène gardée, `creative_transcribe_audio` avec
   `model_id: "eleven_scribe_v1"`, le même `flow_id` et `connect_from: [<node_id du nœud tts de la scène>]` (gratuit,
   ~10 s). Lancer toutes les scènes d'un coup, puis `creative_get_flow_run_status` → pour chaque transcription, enregistrer
   la liste `words` telle quelle (`[{"text","start","end"}, ...]`) dans `work/<date>/w01.json`, `w02.json`…
   (ou télécharger `words_download_url`). Si une transcription échoue, la scène garde l'ancien calcul (estimation).

## 5. Générer les images

- 8 à 10 images différentes par vidéo (une image peut servir à 2 scènes avec un cadrage différent).
- `creative_generate_image`, même `flow_id`, `model_id: "gpt-image-2.5-sunburst"`, `generations_count: 1`.
- Chaque prompt commence par : `2D storybook cartoon illustration, warm colors, clean bold outlines, soft painterly
  shading, no text.` puis la scène en anglais. Décrire chaque personnage **exactement avec les mêmes mots** dans toutes
  les images (âge, silhouette, moustache, vêtements, couleurs) pour qu'il reste reconnaissable.
- Composition large (16:9) avec le sujet important bien visible : le moteur recadre une bande verticale et se déplace
  dedans. Pas de texte dans l'image. Rien de sanglant.
- Lancer les images en parallèle, attendre ~60 s, `creative_get_generations` → regarder chaque aperçu (position des
  personnages) → télécharger `full_res_url` en `img01.png`…

## 6. Monter la vidéo

1. Dans `work/<date>/`, écrire `scenes.json` (format en tête de `render.py`) : pour chaque scène `image`, `audio`,
   `text` (texte exact dit, sans les tags), et `cam` = mouvement de caméra choisi d'après l'aperçu :
   `[[0, cx, cy, h], [1, cx, cy, h]]` (fractions de l'image ; `h` = hauteur visible, 0.55 à 1.0). Faire bouger : un
   travelling d'un personnage vers un autre, ou un zoom lent sur un visage. Scène 1 : partir du détail le plus fort.
   `highlights` = 15 à 25 mots-clés en minuscules (noms, dates, mots forts) affichés en jaune.
   Ajouter à chaque scène `"words": "wNN.json"` (§4.5) : les sous-titres apparaissent alors exactement quand les mots
   sont dits, par groupes de 2 à 4 mots coupés aux virgules, et le mot prononcé s'allume en jaune avec un petit rebond.
2. Planche de contrôle : `python3 histoires-oubliees/render.py work/<date> stills` → **regarder** `planche.jpg`
   (personnages bien cadrés, sous-titres lisibles, rien de coupé). Corriger les `cam` si besoin.
3. Rendu : `python3 histoires-oubliees/render.py work/<date>` → `video.mp4`. La durée doit être **≥ 61 s** ; sinon
   ajouter une scène (une phrase vraie de plus) avant la question finale et refaire.
4. Copier en `histoires-oubliees/videos/<date>_<slug>.mp4`.

## 7. Préparer les publications (sans publier)

1. Commit + push des vidéos (et scripts, `history.json`) ; vérifier chaque lien raw avec `curl -sIL` (200 + taille).
   Le transfert direct `localFile` vers vidIQ est bloqué dans la session : toujours passer par le lien raw.
2. `vidiq_video_upload` avec `url` = le lien raw → `uploadId` (statut `ready`).
3. `vidiq_social_post_draft_create` : `media: [{"type":"video","id":"<uploadId>"}]`, `publishAt` =
   `<date>T18:30:00+01:00` (heure d'hiver ; `+02:00` de fin mars à fin octobre), `text` = description, et les 3
   destinations avec les réglages du tableau §0 (YouTube : `title`, `privacyStatus`, `categoryId`, `tags`, `text`).
   Description : 1 phrase d'accroche + « Histoire vraie » + la question finale, puis **exactement 5 hashtags**
   (toujours `#histoirevraie #histoire`, puis 3 liés au sujet). Pas d'emoji en excès (1 maximum).
4. Ne pas proposer les retouches payantes de vidIQ (sous-titres, coupe des pauses) : les vidéos ont déjà leurs
   sous-titres.

## 8. Demander la validation à Florimond

- Couvertures : pour chaque vidéo, préparer 2 ou 3 images de couverture **sans aucun texte**, au format vertical
  1080x1920 (recadrage 9:16 des images de la vidéo sur le sujet le plus fort : personnage, lieu emblématique), nommées
  `Couverture <Sujet> 1.jpg`… Florimond écrit lui-même le titre et pose la couverture (demande du 10/12/2026).
  Les envoyer avec les MP4.
- Un seul message (SendUserMessage) : pour chaque vidéo, le numéro, la date de publication, le sujet, la durée, et la
  description ; puis envoyer les MP4 (SendUserFile). Terminer par : « Réponds "ok pour tout", ou "ok sauf 2, 5" pour que
  je refasse certaines vidéos. Tant que tu n'as pas répondu, rien n'est publié. »
- Quand il valide : `vidiq_social_post_publish` pour chaque brouillon validé (avec sa `revision`) en passant
  `publicationIds` = **seulement les destinations TikTok et Instagram**, puis vérifier le résultat de chaque destination.
  **YouTube n'est pas publié ici** : le forfait gratuit vidIQ n'autorise que **3 envois YouTube par jour** (remis à zéro
  à minuit heure du Pacifique, soit 9:00 à Paris). Exception : la vidéo du jour même ou du lendemain peut partir tout de
  suite si le quota le permet. Les autres envois YouTube sont faits par la tâche quotidienne (§11).
  Dans `history.json` : `status: "scheduled"`, `valide_par_florimond: true`, `youtube_publicationId`,
  `revision` (celle du brouillon validé) et `youtube: "pending"` (ou `"done"` s'il est parti). Commit + push.
- S'il refuse une vidéo : la refaire (nouveau sujet ou correction demandée), nouveau brouillon, nouvelle validation.

## 9. history.json

Une entrée par vidéo : `{"date", "slug", "sujet", "type", "duree_s", "uploadId", "postId", "revision", "status",
"valide_par_florimond", "youtube_publicationId", "youtube"}` (`status` : `draft` puis `scheduled` ; `youtube` :
`pending` puis `done`). Supprimer du dépôt les MP4 de plus de 14 jours (déjà publiés) pour garder le
dépôt léger.

## 10. En cas de problème

Si une étape échoue deux fois (voix, images, rendu, import vidIQ), ne pas insister : finir les autres vidéos et dire
précisément à Florimond ce qui bloque et pour quelle date.

## 11. Tâche quotidienne « YouTube du jour » (chaque matin vers 10:00)

1. Cloner le dépôt, lire `history.json`.
2. Pour chaque entrée avec `valide_par_florimond: true`, `youtube: "pending"` et `date` = aujourd'hui (puis, s'il reste
   du quota, les dates déjà passées ou de demain, 3 envois maximum par jour) : `vidiq_social_post_publish` avec le
   `postId`, la `revision` enregistrée et `publicationIds: [youtube_publicationId]`. Florimond a déjà validé ce brouillon
   le dimanche : c'est son accord, il n'y a rien à lui redemander.
   - Si la date de publication du brouillon est déjà passée, ou si le brouillon a changé (révision refusée), mettre
     d'abord l'heure à jour avec `vidiq_social_post_draft_update` (aujourd'hui 18:30, `replaceScheduled` si demandé)
     sans toucher au contenu, puis publier avec la nouvelle révision.
3. `vidiq_social_post_status` pour vérifier, puis `youtube: "done"` dans `history.json`, commit + push.
4. Ne rien envoyer à Florimond si tout va bien. S'il y a un problème (compte YouTube déconnecté, quota dépassé,
   échec), lui écrire un message court qui dit quelle vidéo n'est pas partie sur YouTube et pourquoi.
5. Ne jamais publier une entrée sans `valide_par_florimond: true`.
