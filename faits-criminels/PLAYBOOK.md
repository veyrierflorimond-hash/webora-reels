# Faits criminels — mode d'emploi de la fabrication et de la publication

Compte de Florimond (ancien compte de l'agence Webora, réutilisé depuis le 15/12/2026) : une affaire de **meurtre**
ancienne racontée par région de France, en vidéo verticale d'environ 1 minute. Ce fichier est la source de vérité.
Tout est en français.

## 0. Identité et comptes

| Élément | Valeur |
| --- | --- |
| Concept | « Un fait criminel dans ta région… les Bretons, c'est à votre tour. » Une affaire par vidéo, une région à la fois |
| Réseaux | Instagram et TikTok (anciens comptes webora.agence, renommés **Crime en Région**) et YouTube **Crime en Région** |
| Buffer (publication) | connecteur **« Buffer »** (outils `mcp__Buffer__*`), organisation « My organization » `6b0de5ae885702045e94e231` (compte veyrierflo25@gmail.com). Forfait gratuit : 3 chaînes, **10 publications programmées maximum** |
| Chaînes Buffer | Instagram `6b0de65a8541f09ecbfccd5a` ; TikTok `6b10a0758541f09ecb24c5ac` ; YouTube « Crime en Région » `6b216388b77058c040d30ac7` (connecté le 15/12/2026) |
| ⚠️ Ne jamais utiliser | le connecteur « Buffer Histoires Oubliées » (outils `mcp__Buffer_Histoires_Oubli_es__*`) : il est réservé à Histoires Oubliées |
| Voix (ElevenLabs) | **Sid**, voice id `V8kvppYJoYqSL61Tr8Dn`, modèle `eleven_v4`, `generations_count: 1` (choix de Florimond, 15/12/2026 : voix grave, rapide, tendue). Ne jamais changer de voix sans son accord |
| Images (ElevenLabs) | modèle `gpt-image-2.5-sunburst`, `generations_count: 1`, sortie 1280x720 ; **4 images** par vidéo |
| Musique | `histoires-oubliees/musiques/mystere.mp3` (le moteur la trouve tout seul) |
| Hébergement | `faits-criminels/videos/<date>_<slug>.mp4` dans ce dépôt public, lien raw `https://raw.githubusercontent.com/veyrierflorimond-hash/webora-reels/main/faits-criminels/videos/<fichier>` |
| Coût | environ **1 975 crédits ElevenLabs** par vidéo (voix ~1 050, 4 images ~760, transcription ~165) |

Publication **automatique** (décision de Florimond, 15/12/2026) : une vidéo qui passe tous les contrôles (§7) est
programmée sans attendre son accord. Il reçoit les vidéos pour information et peut demander d'en annuler ou d'en refaire.

## 1. Calendrier

- Heure : **19:00 Europe/Paris** (`+01:00` en hiver, `+02:00` de fin mars à fin octobre).
- Jusqu'au **dimanche 3 janvier 2027 inclus** : **4 vidéos par semaine**, les **lundi, mercredi, vendredi et dimanche**
  (pour ménager les crédits ElevenLabs jusqu'au renouvellement de l'abonnement).
- À partir du **lundi 4 janvier 2027** : **une vidéo par jour**.
- Jamais deux vidéos le même jour. Sauter toute date qui a déjà une entrée dans `history.json`.

## 2. Démarrage de la séance

1. Cloner le dépôt, lire ce fichier, `sujets.md` et `history.json`.
2. Crédits ElevenLabs : `account_get_usage` → reste = `character_limit − character_count`. Garder de côté ce dont
   Histoires Oubliées a besoin jusqu'au renouvellement (environ 2 600 crédits par jour restant). Si le reste ne couvre pas
   toutes les vidéos demandées, faire seulement celles qui rentrent et le dire à Florimond.
3. Buffer : `mcp__Buffer__list_channels` (organisation ci-dessus) → vérifier `isDisconnected: false` pour Instagram et
   TikTok, et repérer une éventuelle chaîne YouTube.

## 3. Choisir l'affaire et écrire le script

- Prendre la prochaine affaire « à faire » de `sujets.md` (règles en tête de ce fichier : meurtres uniquement, anciens,
  jugés). Jamais la même région deux fois de suite.
- **Vérifier les faits** avec 2 ou 3 recherches web : dates, noms, lieux, déroulé, verdict. Ne garder que ce qui est solide.
  Si l'accusé a été acquitté ou si la culpabilité est contestée, le dire clairement.
- **Aucun détail sanglant** : pas d'arme décrite, pas de blessures, pas de scène de crime. On raconte l'enquête, le mystère
  et le procès. Instagram limite les vidéos violentes.
- `scripts/<date>_<slug>.txt` : **une ligne = une scène**, 10 à 12 lignes, **170 à 200 mots** (environ 60 à 70 s avec Sid).
  - Ligne 1, toujours : `Un fait criminel dans ta région… Les <gentilé>, c'est à votre tour.`
  - Puis : la date et le contexte, les personnes, le crime (sans détail), l'enquête, 2 ou 3 rebondissements, le verdict,
    la fin surprenante ou le mystère qui reste.
  - Dernière ligne, toujours : `Et toi, tu viens d'où ? Dis-le en commentaire : la prochaine affaire sera peut-être chez toi.`
  - Phrases courtes, présent de narration, aucun chiffre inventé. Les deux-points et points d'interrogation sont séparés
    par une espace (` : `, ` ?`), comme dans l'exemple `scripts/2026-12-15_dominici.txt`.
- Gentilés à utiliser (choix de Florimond) : Bretons ; Normands ; Ch'tis et les Picards ; Alsaciens, les Lorrains et les
  Champenois ; Bourguignons et les Francs-Comtois ; Franciliens ; gens du Centre ; Ligériens ; Néo-Aquitains ; Occitans ;
  Auvergnats et les Rhônalpins ; gens du Sud (PACA) ; Corses. Pour une ville très connue, on peut viser la ville
  (« les Niçois, c'est à votre tour »).

## 4. Voix et sous-titres (une seule génération pour tout le script)

1. `creative_create_flow` nommé `Crime <date> <slug>` ; passer ce `flow_id` à toutes les générations de la vidéo.
2. `creative_generate_speech` : `voice_id: "V8kvppYJoYqSL61Tr8Dn"`, `model_id: "eleven_v4"`, `generations_count: 1`,
   `prompt` = le script, une ligne par phrase, avec la consigne `[rythme rapide, voix tendue et angoissante, comme si un
   danger approchait] ` **répétée au début de chaque ligne** (pas seulement la première). Décision de Florimond, 15/12/2026 :
   avec la consigne au début seulement, l'accroche était parfaite mais la voix changeait pour la suite de l'histoire ; il faut
   la voix de l'accroche du début à la fin. Coût : environ 1 050 crédits au lieu de 620. Ne jamais relancer une génération
   pour « réessayer » sans raison.
3. `creative_transcribe_audio` avec `model_id: "eleven_scribe_v1"`, le même `flow_id` et `connect_from: [<node_id de la voix>]`.
4. Attendre ~45 s, puis `creative_get_generations` (voix) et `creative_get_flow_run_status` (transcription). Télécharger
   dans `work/<date>/` : `voice.mp3` (preview_url) et `words.json` (`words_download_url`). Copier le script en `script.txt`.
5. `python3 faits-criminels/decoupe.py work/<date>` (retire toutes les consignes `[...]` de la transcription) → `v01.mp3`… `w01.json`… et `intro_dur.txt`. S'il signale un écart de
   mots, comparer la transcription au script (un mot dit différemment) et corriger `script.txt` pour qu'il colle à la voix.

## 5. Images (4 par vidéo)

- `creative_generate_image`, même `flow_id`, `model_id: "gpt-image-2.5-sunburst"`, `generations_count: 1`.
- Chaque prompt commence par : `Dark graphic novel illustration, <époque> France, muted desaturated colors, deep shadows,
  moody cinematic lighting, painterly ink style, no text, nothing gory.` puis une **scène large** (16:9), sujet bien visible.
- Les 4 images couvrent l'histoire : (1) le lieu ou les victimes avant le drame, (2) le lieu du crime / l'arrivée des
  gendarmes (sans corps visible), (3) l'enquête ou l'interrogatoire du suspect, (4) le procès ou le dénouement. Décrire chaque
  personnage avec exactement les mêmes mots dans chaque image. Rien de sanglant, aucune arme pointée sur quelqu'un.
- Regarder les aperçus, télécharger `full_res_url` en `img1.png`… `img4.png`.

## 6. Montage

1. Intro animée (carte rouge, roulette des régions, zoom sur la région et le lieu) :
   `python3 faits-criminels/intro.py faits-criminels/assets/regions.geojson work/<date>/intro $(cat work/<date>/intro_dur.txt)
   "<Région exacte du geojson>" "<TITRE LIGNE 1|LIGNE 2>" "<Ville1:lat:lon,Ville2:lat:lon,...>" "<LIEU:lat:lon>"`
   — titre en majuscules coupé en 2 lignes avec `|` (ex. `PROVENCE-ALPES-|CÔTE D'AZUR`, `BRETAGNE` seul possible),
   3 ou 4 grandes villes de la région, et le lieu de l'affaire en majuscules.
2. Carte de fin : `python3 faits-criminels/maps.py faits-criminels/assets/regions.geojson work/<date> "<Région>" "X|Y" <lat> <lon> "<LIEU>"`
   (seul `carte_fin.png` sert).
3. `work/<date>/scenes.json` (exemple complet : `work-exemple/scenes.json`) :
   - `"music": "mystere.mp3"`, `highlights` = 15 à 25 mots-clés en minuscules (noms, lieux, dates, « mort », « tueur »…).
   - Scène 1 : `{"frames": "intro", "audio": "v01.mp3", "text": <ligne 1>, "words": "w01.json", "nocap": true}`.
   - Scènes 2 à N-1 : `image` (img1…img4, chaque image sert à 2 ou 3 scènes avec un cadrage différent), `audio`, `text`,
     `words`, `cam` = `[[0, cx, cy, h], [1, cx, cy, h]]` choisi d'après l'aperçu (travelling d'un personnage à l'autre ou
     zoom lent sur un visage ; `h` entre 0.55 et 1.0).
   - Dernière scène : `carte_fin.png`, `cam` `[[0,.5,.5,1.0],[1,.5,.5,.94]]`.
   - **Pas de `headline`** (gros titres en haut supprimés à la demande de Florimond, 15/12/2026) : seulement les sous-titres.
4. `python3 faits-criminels/render.py work/<date> stills` → **regarder** `planche.jpg` ; puis
   `python3 faits-criminels/render.py work/<date>` → `video.mp4` (55 à 80 s). Copier en `faits-criminels/videos/<date>_<slug>.mp4`.

## 7. Contrôles automatiques (tous obligatoires)

Faits vérifiés par 2 ou 3 sources ; affaire de meurtre ancienne et jugée ; rien de sanglant dans le texte ni les images ;
planche regardée (cadrage, sous-titres lisibles, intro correcte avec la bonne région) ; durée entre 55 et 80 s ;
lien raw en 200 après push ; asset Buffer prêt ; description avec exactement 5 hashtags ; titre YouTube ≤ 100 caractères.
Tout est bon → `status: "prete"`, `prete_a_publier: true`. Un contrôle échoue → corriger une fois ; sinon `status: "bloquee"`
avec la raison, et le dire à Florimond.

Description (une pour tous les réseaux) : une phrase d'accroche sur l'affaire (avec la région), la question
« Et toi, tu viens d'où ? 👇 », puis **exactement 5 hashtags** : `#faitdivers #affairecriminelle #truecrime` + la région
+ la ville (ex. `#provence #lurs`). Titre YouTube : `<Affaire> : un fait criminel dans ta région #shorts` (≤ 100 caractères).

## 8. Hébergement et mise en file Buffer

1. Commit + push (vidéos, scripts, `history.json`, `sujets.md` mis à jour) ; vérifier le lien raw (`curl -sIL` : 200 + taille).
2. `mcp__Buffer__upload_asset` (`organizationId`, `url` = lien raw, `name` = nom du .mp4) → `buffer_asset_id` ; si
   `processing`, vérifier avec `list_assets` jusqu'à `ready`. Si l'envoi par lien échoue, utiliser `file` (nom + taille) puis
   le PUT indiqué. Un fichier envoyé ne publie rien.
3. Mise en file (limite Buffer : 10 publications programmées) : `list_posts` (`status: ["scheduled"]`) → N. Par date
   croissante, tant que N + 3 ≤ 9 (3 réseaux : 3 vidéos d'avance au maximum), créer une publication par réseau avec `create_post`,
   `mode: "customScheduled"`, `schedulingType: "automatic"`, `dueAt` = `<date>T19:00:00+01:00`, `text` = la description,
   `assets: [{"video": {"id": "<buffer_asset_id>"}}]` :
   - Instagram : `metadata.instagram = {"type": "reel", "shouldShareToFeed": true}` ;
   - TikTok : `metadata.tiktok = {"isAiGenerated": true}` ;
   - YouTube : `metadata.youtube = {"type": "short", "title": "<titre>", "categoryId": "24", "privacy": "public", "isAiGenerated": true}`.
   Noter les ids dans `buffer_posts`, `status: "scheduled"`. Les vidéos qui ne rentrent pas attendent : la tâche du matin
   (§10) les ajoute au fur et à mesure.
4. Une date déjà passée → mettre la vidéo au prochain jour libre du calendrier (§1) et mettre à jour `date`.
5. Si `create_post` échoue sur un réseau : ne pas recréer les réseaux déjà programmés ; réessayer une fois, sinon prévenir
   Florimond (vidéo, réseau, message d'erreur). Si Buffer ne répond pas, réessayer quelques minutes plus tard.

## 9. Couvertures et message à Florimond (pour information, sans attendre de réponse)

Couvertures (demande de Florimond, 15/12/2026) : pour chaque vidéo, **3 couvertures qui reprennent le titre de la vidéo,
« L'affaire <Nom> : un fait criminel dans ta région »** (le même que le titre YouTube), au format vertical 1080x1920.
Outil : `python3 faits-criminels/couverture.py <illustration> <centre_x> "<RÉGION COURTE> · <ANNÉE>" "L'AFFAIRE <NOM>"
"UN FAIT CRIMINEL|DANS TA RÉGION" "" "<sortie>" [haut|bas]` → « L'AFFAIRE <NOM> » en blanc, « UN FAIT CRIMINEL / DANS TA
RÉGION » en rouge, badge rouge `PROVENCE · 1952` au-dessus (région en nom court : PROVENCE, BRETAGNE, NORMANDIE,
HAUTS-DE-FRANCE, GRAND EST, BOURGOGNE, FRANCHE-COMTÉ, ÎLE-DE-FRANCE, CENTRE, PAYS DE LA LOIRE, NOUVELLE-AQUITAINE,
OCCITANIE, AUVERGNE, RHÔNE-ALPES, CORSE). Exemple : `couverture.py img.png 0.21 "PROVENCE · 1952" "L'AFFAIRE DOMINICI"
"UN FAIT CRIMINEL|DANS TA RÉGION" "" "Couverture Dominici 1.jpg" bas`.
- Une illustration différente par couverture, cadrée sur le visage ou le lieu le plus fort. **Le texte ne cache jamais un
  visage** : `bas` quand le personnage est en haut de l'image, `haut` sinon. Regarder les 3 couvertures avant de les envoyer.
- Noms : `Couverture <Affaire> 1.jpg`, `2.jpg`, `3.jpg`. Noter `couvertures_envoyees: true` dans l'entrée de `history.json` une fois envoyées.

Message : pour chaque vidéo, date de publication, affaire, région, durée, description ; puis les MP4 et les couvertures
(SendUserFile). Terminer par :
« Tout est programmé automatiquement. Si tu veux en annuler ou en faire refaire une, dis-le-moi. »
S'il demande d'annuler : `delete_post` sur ses publications, `status: "annulee"`.

## 10. Tâche du matin (tous les jours)

1. Cloner le dépôt, lire `history.json`.
2. Bilan : `list_posts` avec `status: ["sent", "error"]` depuis la veille. Une erreur → prévenir Florimond.
   Quand tous les réseaux d'une vidéo sont `sent` → `status: "sent"`.
3. Compléter la file (§8.3) avec les vidéos `prete_a_publier: true` pas encore programmées.
4. Couvertures : toute vidéo programmée sans `couvertures_envoyees: true` (et dont la date n'est pas passée) → refaire ses
   couvertures depuis ses illustrations (§9 ; si les illustrations ne sont plus là, recadrer des images tirées du MP4
   avec ffmpeg, sans sous-titres visibles) et les envoyer à Florimond avec la date et l'affaire.
5. **Couverture du jour** (demande de Florimond, 20/12/2026) : si une vidéo `scheduled` ou `sent` a la date du jour et n'a pas
   `couverture_du_jour: true`, lui envoyer **une seule** couverture finie avec le titre (§9), même si les 3 couvertures ont déjà
   été envoyées avec la vidéo. Image : le visage ou le lieu le plus fort, tirée du MP4 à un instant **sans sous-titre** (début de
   scène), éclaircie avec `ffmpeg -vf "eq=gamma=1.35:saturation=1.1"`, puis `couverture.py`. La regarder avant l'envoi. Nom :
   `Couverture <Affaire>.jpg`. Envoi par SendUserFile + une notification courte. Puis noter `couverture_du_jour: true`.
   Pas de vidéo ce jour-là → pas de couverture.
6. Commit + push de `history.json`. Si tout va bien, ne rien envoyer d'autre que la couverture du jour.

## 11. history.json

Une entrée par vidéo : `{"date", "slug", "sujet", "region", "duree_s", "description", "titre_youtube", "buffer_asset_id",
"buffer_posts", "status", "prete_a_publier"}`. `status` : `prete` → `scheduled` → `sent` (ou `bloquee`, `annulee`, `error`).
Supprimer du dépôt les MP4 publiés depuis plus de 14 jours.
