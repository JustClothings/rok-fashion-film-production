# Message vocal — texte et direction de voix

## Texte (≈ 16 s de voix, de 00:00:10 à 00:00:27)

Version pour ElevenLabs (les balises `<break>` créent les pauses) :

```
Hey, c'est moi… <break time="0.5s"/> Je sais qu'il est tard. <break time="0.3s"/> Je voulais juste te dire un truc. <break time="0.6s"/> Arrête de douter de toi. <break time="1.0s"/> Les belles pièces ne perdent jamais leur valeur… <break time="0.6s"/> Toi non plus. <break time="0.6s"/> Allez, dors bien. Je t'aime.
```

## Direction de voix

- Femme, 25–35 ans, française, timbre chaud et un peu grave.
- Ton intime, comme une amie proche qui parle doucement la nuit : sourire dans la voix, pas de jeu dramatique.
- Débit lent, un peu plus lent sur « Toi non plus. ».
- Respirations audibles avant « Hey » et avant « Les belles pièces ».

Réglages ElevenLabs (modèle multilingue) : stabilité 40–50 %, similarité 75 %, style 10–20 %.

## Effet « messagerie »

Une fois la voix enregistrée, applique :
- un filtre passe-bande entre 300 et 3 400 Hz, mélangé à 70 % pour garder un peu de chaleur ;
- une légère compression ;
- un bip de messagerie juste avant (00:00:09:00).

## Mixage

- Voix à −14 LUFS.
- Bruit de fond et musique au moins 15 dB sous la voix.

## À cocher à la publication

Si la voix est une voix IA réaliste, active « Contenu généré par IA » sur Instagram et TikTok.

## Monter la vidéo

1. Dépose les 4 images dans `keyframes/` : `p1-coiffeuse.jpg`, `p2-lit.jpg`, `p3-visage.jpg`, `p4-fenetre.jpg`.
2. Dépose la voix ElevenLabs dans ce dossier sous le nom `voix.mp3` (ou `.wav`, `.m4a`).
3. Lance `./build.sh`. La vidéo sort dans `reel-message-vocal.mp4`.

La voix est placée à 9,7 s : sa respiration commence là, et « Hey » arrive vers 10 s. Si le premier mot tombe ailleurs, relance avec un autre départ, par exemple `VOICE_START=9.5 ./build.sh`.

Pour refaire les images, supprime `video.mp4`. Pour refaire les bruitages, supprime `sfx.wav`.
