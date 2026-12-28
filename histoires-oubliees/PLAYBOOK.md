# Histoires Oubliées — mode d'emploi de la fabrication et de la publication

Chaîne de Florimond : une histoire vraie et surprenante par jour, racontée en dessin animé 2D, environ 1 min 05,
publiée à **18:30 Europe/Paris** sur TikTok, Instagram et YouTube Shorts via le connecteur
**« Buffer Histoires Oubliées »** (depuis la série du 14/12/2026 ; les vidéos jusqu'au 13/12 sont parties par vidIQ,
voir §12).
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
| Buffer (publication) | connecteur **« Buffer Histoires Oubliées »** (outils `mcp__Buffer_Histoires_Oubli_es__*`), compte histoiresoublieespro@gmail.com, `organizationId` `6b1b0a87616325b9801593d3`, forfait gratuit : 3 chaînes, **10 publications programmées maximum** |
| Chaînes Buffer | YouTube « Histoires Oubliées » `6b1b0b655ead0a865d882b1d` ; TikTok les.histoiresoubliees `6b1b0b3f5ead0a865d882951` ; Instagram histoireoubliees `6b1b0b255ead0a865d882818` |
| ⚠️ Ne jamais utiliser | le connecteur « Buffer » tout court (outils `mcp__Buffer__*`) : c'est le compte **Webora**, rien d'Histoires Oubliées ne doit y aller |
| Hébergement des vidéos | `histoires-oubliees/videos/<date>_<slug>.mp4` dans ce dépôt public, lien raw `https://raw.githubusercontent.com/veyrierflorimond-hash/webora-reels/main/histoires-oubliees/videos/<fichier>` |

Publication **entièrement automatique** (décision de Florimond, 10/12/2026) : plus de validation à attendre. Une vidéo
est publiée seulement si elle passe tous les **contrôles automatiques** (§8). Florimond reçoit les vidéos pour
information et peut demander d'en annuler ou d'en refaire une à tout moment (« annule la 3 », « refais la 5 »).
Les anciennes vidéos (jusqu'au 13/12) ont été validées par lui à la main (`valide_par_florimond: true`).

## 1. Démarrage de la session

1. Cloner le dépôt (`git clone --depth 1`), lire ce fichier en entier, `sujets.md` et `history.json`.
2. Crédits ElevenLabs : `account_get_usage` → reste = `character_limit − character_count`. Une vidéo coûte environ
   **2 600 crédits**. Garder **au moins 4 000 crédits** de côté pour les réels Webora. Si le reste ne couvre pas toutes
   les vidéos demandées, faire seulement celles qui rentrent et le dire à Florimond (avec la date de renouvellement).
3. Buffer : `mcp__Buffer_Histoires_Oubli_es__list_channels` (organisation ci-dessus) → les 3 chaînes doivent avoir
   `isDisconnected: false`. Sinon, préparer quand même les vidéos et demander à Florimond de reconnecter la chaîne sur
   buffer.com (compte histoiresoublieespro@gmail.com). Si le connecteur « Buffer Histoires Oubliées » est absent de la
   session, le dire à Florimond : il doit l'ajouter à la tâche planifiée.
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
   Musique de fond (décision de Florimond, 10/12/2026) : ajouter `"music": "<fichier>"` en haut de `scenes.json`, en
   choisissant dans `histoires-oubliees/musiques/` l'ambiance qui colle à l'histoire : `mystere.mp3` (énigmes,
   vols, arnaques, légendes), `aventure.mp3` (survie, exploits, voyages), `drame.mp3` (catastrophes, guerres, destins
   tragiques), `leger.mp3` (histoires drôles ou absurdes). Éviter la même ambiance plus de 2 jours de suite si possible.
   Le moteur la met très bas sous la voix (environ 17 dB dessous), la remonte un peu quand la voix s'arrête, avec
   fondus. Ne pas changer `MUSIC_DB` sans l'accord de Florimond. Ne jamais utiliser de musique connue (droits).
   Ajouter à chaque scène `"words": "wNN.json"` (§4.5) : les sous-titres apparaissent alors exactement quand les mots
   sont dits, par groupes de 2 à 4 mots coupés aux virgules, et le mot prononcé s'allume en jaune avec un petit rebond.
2. Planche de contrôle : `python3 histoires-oubliees/render.py work/<date> stills` → **regarder** `planche.jpg`
   (personnages bien cadrés, sous-titres lisibles, rien de coupé). Corriger les `cam` si besoin.
3. Rendu : `python3 histoires-oubliees/render.py work/<date>` → `video.mp4`. La durée doit être **≥ 61 s** ; sinon
   ajouter une scène (une phrase vraie de plus) avant la question finale et refaire.
4. Copier en `histoires-oubliees/videos/<date>_<slug>.mp4`.

## 7. Préparer les publications (sans publier)

1. Commit + push des vidéos (et scripts, `history.json`) ; vérifier chaque lien raw avec `curl -sIL` (200 + taille).
2. `mcp__Buffer_Histoires_Oubli_es__upload_asset` avec `organizationId` et `url` = le lien raw (`name` = le nom du
   fichier .mp4) → `buffer_asset_id`. Si le statut est `processing`, vérifier avec `list_assets` jusqu'à `ready`.
   On peut le faire dès la fabrication : un fichier envoyé ne publie rien et ne compte pas dans les 10 publications.
3. Écrire pour chaque vidéo (dans `history.json`) la description et le titre YouTube :
   Description : 1 phrase d'accroche + « Histoire vraie » + la question finale, puis **exactement 5 hashtags**
   (toujours `#histoirevraie #histoire`, puis 3 liés au sujet). Pas d'emoji en excès (1 maximum).
   Titre YouTube : ≤ 100 caractères, finissant par ` #shorts`.
4. **Ne rien créer dans Buffer avant les contrôles du §8** (pas de brouillon Buffer : ils compliquent le compte des 10).

## 8. Contrôles automatiques et envoi pour information

- Contrôles, pour chaque vidéo (tous obligatoires) : faits vérifiés par 2 ou 3 sources solides (§2) ; durée ≥ 61 s ;
  planche de contrôle regardée (personnages bien cadrés, sous-titres lisibles, rien de coupé, rien de sanglant) ;
  chaque `wNN.json` correspond au texte de sa scène ; lien raw en 200 ; `buffer_asset_id` prêt ; description avec
  exactement 5 hashtags ; titre YouTube ≤ 100 caractères finissant par ` #shorts`.
  Tout est bon → `status: "prete"`, `prete_a_publier: true`. Un contrôle échoue → corriger (une fois) ; si ça échoue
  encore, ne pas publier cette vidéo (`status: "bloquee"`, avec la raison) et le dire à Florimond.
- Puis appliquer tout de suite la **mise en file Buffer** (§8 bis) : elle programme les vidéos les plus proches
  (3 jours d'avance au maximum) ; les autres attendent et la tâche du matin (§11) les ajoute au fur et à mesure.
- Couvertures (modèle imposé par Florimond le 28/12/2026, remplace la règle « sans texte » du 10/12) : pour chaque
  vidéo, **3 couvertures finies avec le titre**, 1080x1920, faites avec
  `python3 histoires-oubliees/couverture.py <imgNN.png> <centre_x> "<LIGNE 1|LIGNE 2|LIGNE 3>" "Couverture <Sujet> 1.jpg"`.
  Le modèle : illustration pleine (sans bandeau ni dégradé), pastille jaune arrondie « HISTOIRE VRAIE » (texte noir)
  juste sous le milieu, puis le titre du sujet en MAJUSCULES, Poppins ExtraBold (`polices/`), centré, contour noir
  épais, sur 2 ou 3 lignes : lignes blanches et **dernière ligne en jaune** (ex. « L'ENFANT / SAUVAGE DE /
  L'AVEYRON »). Une illustration différente par couverture, cadrée sur le personnage ; le texte ne cache jamais un
  visage (sinon changer le 5e argument `y_badge` ou le recadrage). **Taille du titre fixe (116)**, identique aux
  couvertures déjà publiées sur Instagram (Pape Formose, Phineas Gage…) : ne jamais agrandir le texte pour remplir la
  largeur ; si une ligne est trop longue, la couper autrement (correction de Florimond, 28/12/2026). Regarder les 3
  couvertures avant de les envoyer.
  Ne plus envoyer de couvertures sans texte.
- Message à Florimond (SendUserMessage), **pour information, sans attendre de réponse** : pour chaque vidéo la date
  de publication, le sujet, la durée et la description, puis les MP4 et les couvertures (SendUserFile). Terminer par :
  « Tout est programmé automatiquement. Si tu veux en annuler ou en faire refaire une, dis-le-moi. »
- S'il demande d'annuler ou de refaire une vidéo : `delete_post` sur ses 3 publications Buffer (si programmées),
  `status: "annulee"` ou refaire la vidéo, puis la remettre en file.

## 8 bis. Mise en file Buffer (3 vidéos d'avance, 9 publications au maximum)

1. `mcp__Buffer_Histoires_Oubli_es__list_posts` (`organizationId`, `status: ["scheduled"]`) → N = nombre de
   publications programmées. Limite du forfait : 10 ; on s'arrête à **9** (3 vidéos × 3 réseaux).
2. Prendre les entrées `prete_a_publier: true` et `status: "prete"`, par date croissante. Tant que N + 3 ≤ 9 :
   créer les 3 publications de la vidéo avec `create_post`, `mode: "customScheduled"`, `schedulingType: "automatic"`,
   `dueAt` = `<date>T18:30:00+01:00` (heure d'hiver ; `+02:00` de fin mars à fin octobre), `text` = la description,
   `assets: [{"video": {"id": "<buffer_asset_id>"}}]` :
   - TikTok (`6b1b0b3f5ead0a865d882951`) : `metadata.tiktok = {"isAiGenerated": true}` ;
   - Instagram (`6b1b0b255ead0a865d882818`) : `metadata.instagram = {"type": "reel", "shouldShareToFeed": true}` ;
   - YouTube (`6b1b0b655ead0a865d882b1d`) : `metadata.youtube = {"type": "short", "title": "<titre #shorts>",
     "categoryId": "27", "privacy": "public"}`, et **`dueAt` = `<date>T19:30:00+01:00`** (décision de Florimond,
     17/12/2026 : YouTube refusait à 18:30 pour « limite quotidienne » trois soirs de suite et acceptait à 19:30).
     TikTok et Instagram restent à 18:30.
   Noter les 3 ids dans `buffer_posts` (`tiktok`, `instagram`, `youtube`), `status: "scheduled"`, N += 3.
3. Si la date d'une vidéo prête est déjà passée (ou 18:30 aujourd'hui est passé), la mettre au premier jour libre
   (sans vidéo prévue) à 18:30, mettre à jour sa `date` dans `history.json` et le signaler à Florimond.
4. Jamais deux vidéos le même jour. Jamais une vidéo sans `prete_a_publier: true`. Jamais le connecteur
   « Buffer » de Webora.
5. Si `create_post` échoue sur un réseau : ne pas recréer les réseaux déjà programmés ; réessayer une fois ce réseau,
   sinon noter l'erreur et prévenir Florimond (quelle vidéo, quel réseau, quel message d'erreur).

## 9. history.json

Une entrée par vidéo : `{"date", "slug", "sujet", "type", "duree_s", "plateforme", "description", "titre_youtube",
"buffer_asset_id", "buffer_posts", "status", "prete_a_publier"}`.
`plateforme` : `"buffer"` pour les nouvelles vidéos (`"vidiq"` pour les anciennes, qui ont à la place `uploadId`,
`postId`, `revision`, `youtube_publicationId`, `youtube`, `valide_par_florimond`). `status` : `draft` → `prete` →
`scheduled` → `sent` (ou `error`, `bloquee`, `annulee`). Supprimer du dépôt les MP4 de plus de 14 jours (déjà publiés) pour garder le dépôt léger.

## 10. En cas de problème

Si une étape échoue deux fois (voix, images, rendu, import vidIQ), ne pas insister : finir les autres vidéos et dire
précisément à Florimond ce qui bloque et pour quelle date.

## 11. Tâche quotidienne du matin (vers 10:00)

Publication automatique décidée par Florimond (10/12/2026) : programmer les vidéos prêtes ne demande aucun accord.

1. Cloner le dépôt, lire `history.json`.
2. **Bilan d'hier** : `list_posts` sur l'organisation Buffer Histoires Oubliées avec `status: ["sent", "error"]` et
   `dueAt` de la veille à maintenant. Une publication en `error` → prévenir Florimond (vidéo, réseau, message
   d'erreur). Quand les 3 réseaux d'une vidéo sont `sent` → `status: "sent"`.
3. **Compléter la file** : appliquer §8 bis (3 vidéos d'avance, 9 publications au maximum).
4. **Anciennes vidéos vidIQ** (`plateforme: "vidiq"` ou sans `plateforme`) : appliquer §12 tant qu'il en reste avec
   `youtube: "pending"`.
5. Commit + push de `history.json`.
6. Ne rien envoyer à Florimond si tout va bien. En cas de problème (chaîne déconnectée, erreur de publication, plus
   aucune vidéo prête en réserve alors que la file est vide demain), lui écrire un message court en français.
7. Ne jamais programmer une entrée sans `prete_a_publier: true`, et ne jamais toucher au Buffer de Webora.

## 12. Ancien circuit vidIQ (vidéos jusqu'au 13/12/2026)

TikTok et Instagram de ces vidéos sont déjà programmés dans vidIQ : ne pas y toucher. Seul YouTube reste à envoyer,
le jour même, par la tâche du matin (le forfait gratuit vidIQ limite à 3 envois YouTube par jour) :
1. Pour chaque entrée `valide_par_florimond: true`, `youtube: "pending"` et `date` = aujourd'hui (puis les dates déjà
   passées, 3 envois maximum) : `vidiq_social_post_publish` avec le `postId`, la `revision` enregistrée et
   `publicationIds: [youtube_publicationId]`.
   - Si la révision est refusée ou la date passée : `vidiq_social_post_draft_get` pour la révision actuelle (ou
     `vidiq_social_post_draft_update` pour remettre l'heure à aujourd'hui 18:30, sans toucher au contenu), puis publier.
2. `vidiq_social_post_status` pour vérifier, puis `youtube: "done"` dans `history.json`.
3. Problème (compte déconnecté, quota, échec) → message court à Florimond : quelle vidéo n'est pas partie et pourquoi.
