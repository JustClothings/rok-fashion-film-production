# Message vocal — texte et direction de voix

## Texte (≈ 25 s de voix, de 00:00:06,6 à 00:00:31,4)

Elle décroche : c'est un appel en direct de sa meilleure amie (« bestie »), pas un répondeur.

Version pour ElevenLabs (les balises `<break>` créent les pauses) :

```
Hey, c'est moi. <break time="0.2s"/> Je t'appelle juste pour te rappeler un truc. <break time="0.3s"/> T'es belle, t'es forte… t'es incroyable. <break time="0.4s"/> Parfois, on a besoin qu'on nous le redise. <break time="0.4s"/> T'es exactement là où tu dois être. <break time="0.8s"/> Et je suis fière de toi. <break time="0.2s"/> Vraiment. <break time="0.4s"/> Comme les belles pièces, ta valeur ne bouge pas. <break time="0.5s"/> Allez, dors bien. <break time="0.3s"/> Je t'aime.
```

## Direction de voix

- Femme, 25–35 ans, française, timbre chaud et un peu grave.
- Ton intime, comme une amie proche qui parle doucement la nuit : sourire dans la voix, pas de jeu dramatique.
- Débit lent, un peu plus lent sur « Toi non plus. ».
- Respirations audibles avant « Hey » et avant « Comme les belles pièces ».

Réglages ElevenLabs (modèle multilingue) : stabilité 40–50 %, similarité 75 %, style 10–20 %.

## Effet « téléphone »

Une fois la voix enregistrée, applique :
- un filtre passe-bande entre 300 et 3 400 Hz, mélangé à 70 % pour garder un peu de chaleur ;
- une légère compression ;

## Mixage

- Voix à −14 LUFS.
- Bruit de fond et musique au moins 15 dB sous la voix.

## À cocher à la publication

Si la voix est une voix IA réaliste, active « Contenu généré par IA » sur Instagram et TikTok.

## Monter la vidéo

1. Dépose les images dans `keyframes/` : `a-coiffeuse-dos.jpg`, `b-appel.jpg`, `c-miroir.jpg`, `d-fenetre-sac.jpg`, `p1-coiffeuse.jpg`, `p2-lit.jpg`, `p3-visage.jpg`, `p4-fenetre.jpg`.
2. Dépose la voix ElevenLabs dans ce dossier sous le nom `voix.mp3` (ou `.wav`, `.m4a`).
3. Lance `./build.sh`. La vidéo sort dans `reel-message-vocal.mp4`.

La voix est placée à 6,6 s, juste après le décroché : sa respiration commence là, et « Hey » arrive vers 6,8 s. Si le premier mot tombe ailleurs, relance avec un autre départ, par exemple `VOICE_START=6.4 ./build.sh`.

Pour refaire les images, supprime `video.mp4`. Pour refaire les bruitages, supprime `sfx.wav`.
