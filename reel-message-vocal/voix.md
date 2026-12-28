# Message vocal — texte et direction de voix

## Texte (≈ 29 s de voix, de 00:00:04,3 à 00:00:33,7)

Elle décroche à 3 s : c'est sa meilleure amie (« bestie ») en direct. Le rythme suit la référence : des mots courts, beaucoup de petites pauses.

Version pour ElevenLabs (les balises `<break>` créent les pauses) :

```
T'es la plus belle, <break time="0.1s"/> incroyable, capable, une personne forte. <break time="0.2s"/> Et… je voulais juste te le rappeler. <break time="0.5s"/> Parce que parfois, on a besoin qu'on nous le redise. <break time="0.4s"/> T'es là pour une raison. <break time="0.8s"/> T'es exactement là où tu dois être. <break time="0.7s"/> Et tu vas y arriver. <break time="1.0s"/> Je t'aime, et je suis fière de toi. <break time="0.3s"/> Et tu comptes vraiment. <break time="0.6s"/> Le monde est plus beau parce que t'es là. <break time="0.8s"/> Continue, <break time="0.2s"/> continue de briller. <break time="0.3s"/> Et n'oublie pas : tu vas y arriver.
```

## Direction de voix

- Femme, 25–35 ans, française, timbre chaud et un peu grave.
- Ton intime, comme une amie proche qui parle doucement la nuit : sourire dans la voix, pas de jeu dramatique.
- Débit lent, un peu plus lent sur « Toi non plus. ».
- Respirations audibles avant « T'es la plus belle » et avant « Je t'aime ».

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

La voix est placée à 4,1 s, juste après le décroché : « T'es la plus belle » arrive vers 4,3 s. Si le premier mot tombe ailleurs, relance avec un autre départ, par exemple `VOICE_START=3.9 ./build.sh`.

Pour refaire les images, supprime `video.mp4`. Pour refaire les bruitages, supprime `sfx.wav`.

## Voix incluse (Chatterbox Multilingual)

La voix de la vidéo est générée en local avec Chatterbox Multilingual (Resemble AI, licence MIT), en français.
Le timbre vient d'un court extrait de la voix Piper « siwis » (CC BY 4.0), donné comme référence. Aucune voix d'une personne réelle n'est clonée.
Chaque passage est généré en 3 prises, transcrites automatiquement (faster-whisper) ; la prise la plus claire est gardée et coupée après son dernier mot.

```
pip install chatterbox-tts faster-whisper "setuptools<81"     # Python 3.11
python3 voix.py fr_FR-siwis-medium.onnx                       # extrait de référence (Piper), voir plus bas
# référence plus grave et plus chaude (~175 Hz, comme le style visé) : Siwis abaissé de ~2,4 demi-tons
ffmpeg -ss 4.2 -to 14.45 -i voix-placee.wav -af "rubberband=pitch=0.87:formant=shifted" -ar 24000 -ac 1 ref.wav
HF_HUB_DISABLE_XET=1 TAKES=3 EXAG=0.65 CFG=0.3 python voix_humaine.py ref.wav   # takes/ + takes.json
python3 voix_place.py                                          # voix-placee.wav + sous-titres recalés sur la voix
rm -f video.mp4 && ./build.sh
```

- Les sous-titres sont recalés sur les mots prononcés.
- Créditer : « Voix : Chatterbox (Resemble AI) / SIWIS (CC BY 4.0) ». L'audio contient le filigrane inaudible de Resemble AI qui signale une voix générée.
- Activer l'étiquette « Contenu généré par IA » sur Instagram et TikTok.
- Musique et sonnerie : originales, générées dans `sfx.py`.

### Extrait de référence (Piper)

```
pip install piper-tts
curl -L -o fr_FR-siwis-medium.onnx      https://huggingface.co/rhasspy/piper-voices/resolve/main/fr/fr_FR/siwis/medium/fr_FR-siwis-medium.onnx
curl -L -o fr_FR-siwis-medium.onnx.json https://huggingface.co/rhasspy/piper-voices/resolve/main/fr/fr_FR/siwis/medium/fr_FR-siwis-medium.onnx.json
```

Pour une voix de studio, dépose une voix ElevenLabs en `voix.mp3` et supprime `voix-placee.wav` : `build.sh` la prendra à la place.
