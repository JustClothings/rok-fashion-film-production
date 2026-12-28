# RÖK — campagne « 3h07 »

**Idée :** la pièce tombe à 3h07, quand tout le monde dort. Chaque visuel est un instant de la nuit, horodaté comme sur un caméscope (`● REC 03:07 AM`). La série raconte la même histoire que le film : l'alerte, le réveil, l'achat, la pièce.

**Signature :** *Une pièce. Une seule chance.*

**Charte :**
- bordeaux capitonné (#5e0e2c → #3d0619)
- crème (#f3e6d3)
- logo RÖK argent chromé
- accroche en serif italique
- textes techniques en Inter 800 majuscules

**Formats :** feed 1080×1350 (4:5) et story 1080×1920 (9:16). Ces deux formats sont produits par `render.js`.

## Les 6 visuels

| # | Heure | Image | Accroche | Source |
|---|---|---|---|---|
| 01 | 03:07 AM | Portrait studio (fait) | Une pièce. Une seule chance. | photo fournie |
| 02 | 03:07 AM | Masque de nuit bordeaux relevé sur le front, téléphone à clapet argent à l'oreille | « Il est en ligne. » | IA, avec référence visage |
| 03 | 03:08 AM | Gros plan : ongles rouges qui touchent l'écran d'un smartphone (écran vide) | Elle est à toi. | IA + écran ajouté au montage |
| 04 | 03:08 AM | Le sac « Clou » seul, fond capitonné bordeaux | « Clou ». 1 seule pièce. | **vraie photo du sac** |
| 05 | 03:09 AM | Elle se rendort, le sac serré contre elle, draps rayés sombres | Vendu. (à elle) | IA pour la scène + vrai sac incrusté |
| 06 | 03:09 AM | Macro des clous argent et du grain du cuir | Le détail fait la pièce. | **vraie photo du sac** |

Le sac n'est jamais généré par IA : les clous, les coutures et la forme seraient inventés, et la photo ne montrerait pas la pièce vendue.

## Prompts (02, 03, 05)

Joins le portrait 01 comme **référence de visage** pour garder la même femme sur toute la série :
- Midjourney : `--oref` (ou `--cref`)
- Flux / Nano Banana : image de référence jointe à la requête

Format conseillé : 4:5, ou 9:16 pour une story.

**Base commune (à placer au début de chaque prompt) :**
> Editorial fashion photograph, same woman as the reference image (long dark hair, brown eyes), deep burgundy quilted tufted backdrop with small silver buttons, warm cream-white and silver accents, soft diffused key light from the left with subtle rim light on the hair, 3:1 lighting ratio, 50mm lens at f/2, shallow depth of field, visible 35mm film grain, nighttime mood

**02 — l'appel**
> [base], she sits up in bed, a deep burgundy silk sleep mask pushed up on her forehead, eyes half-open and sleepy, holding an open silver Y2K flip phone to her ear, red manicured nails, cream satin camisole, three-quarter angle, upper body framing, empty space above her head

**03 — le toucher**
> [base], extreme close-up of a hand with glossy red manicured nails tapping the screen of a black smartphone held in the other hand, the screen is plain and blank, burgundy quilted backdrop out of focus, warm screen glow on the fingertips

**05 — rendormie**
> [base], top-down view, she sleeps on a cream pillow wearing the burgundy silk sleep mask over her eyes, a faint satisfied smile, arms wrapped around an empty space against her chest, dark navy-and-cream striped bedding, soft moonlight

Pour le 05, le vrai sac est ensuite incrusté dans ses bras.

**Prompt négatif (tous) :**
> text, letters, logo, watermark, extra fingers, deformed hands, plastic skin, CGI look, harsh flash, clutter

## Production

1. Mets chaque photo dans `campaign/photos/`, avec le nom indiqué dans `visuals.json`.
2. Ajoute la ligne du visuel dans `visuals.json` (`id`, `img`, `time`, `line` ; `<br>` pour couper la ligne).
3. Lance `node campaign/render.js`. Les fichiers sont créés dans `campaign/out/` : `<id>-feed.png` et `<id>-story.png`.

Les dossiers `photos/` et `out/` ne sont pas publiés sur GitHub, car le dépôt est public.
