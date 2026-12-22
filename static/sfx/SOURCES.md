# Sounds in static/sfx/: where each one comes from

All are free to use with no attribution required (public domain or CC0), or were made for this project.
Each file was cut, made mono and levelled (ffmpeg loudnorm, -18 LUFS) on 2026-12-07 (the bell on 2026-12-21, the bark, the crier's proclamation and the market's murmur on 2026-12-22, with ffmpeg in a throwaway container); see `docs/view/FX_PLAN.md`.

| File | Source | Licence | By |
|---|---|---|---|
| `gulls_laughing_1.mp3` | [Cape May Shorebirds closer.ogg](https://commons.wikimedia.org/wiki/File:Cape_May_Shorebirds_closer.ogg) (laughing gulls, the Caribbean's gull) | Public domain | U.S. Fish and Wildlife Service |
| `gulls_laughing_2.mp3` | [Cape May Shorebirds (distant).ogg](https://commons.wikimedia.org/wiki/File:Cape_May_Shorebirds_(distant).ogg) | Public domain | U.S. Fish and Wildlife Service |
| `gull_1.mp3` | [Gull 1.ogg](https://commons.wikimedia.org/wiki/File:Gull_1.ogg) | Public domain | avphillips |
| `gull_2.mp3` | [Gull 2.ogg](https://commons.wikimedia.org/wiki/File:Gull_2.ogg) | Public domain | avphillips |
| `gull_herring.mp3` | [XC707075 - European Herring Gull - Larus argentatus.mp3](https://commons.wikimedia.org/wiki/File:XC707075_-_European_Herring_Gull_-_Larus_argentatus.mp3) | CC0 | Sonothèque ADVL |
| `rooster_1.mp3` | [Medium rooster crowing.ogg](https://commons.wikimedia.org/wiki/File:Medium_rooster_crowing.ogg) | Public domain | alys |
| `rooster_2.mp3` | [Small rooster crowing.ogg](https://commons.wikimedia.org/wiki/File:Small_rooster_crowing.ogg) | Public domain | alys |
| `donkey.mp3` | [157763 felix-blume a-donkey-is-braying-in-his-enclosure-in-south-of-france.wav](https://commons.wikimedia.org/wiki/File:157763_felix-blume_a-donkey-is-braying-in-his-enclosure-in-south-of-france.wav), first 13 s | CC0 | Felix Blume |
| `bell.mp3` | [200357 bigben12345 pretiosa.ogg](https://commons.wikimedia.org/wiki/File:200357_bigben12345_pretiosa.ogg) (Cologne cathedral's great bell alone; the cathedral's bell, chosen by Daniel of three, 2026-12-21), first 22 s, faded from 18 s | CC0 | BIGBEN12345 |
| `cry_1.mp3` … `cry_5.mp3` | Street cries ("¡Agua fresca, agua!", "¡Pescado fresco!", "¡Casabe, casabe!", "¡Dulces de coco!", "¡Leña, leña!"), cut from one clip made with SJinn `seed-audio-1-0` (task 631677a6), words checked by transcription | Made for this project | SJinn |
| `dog_1.mp3`, `dog_2.mp3` | A street dog's barks, a burst of four and a pair, cut from one clip made with SJinn `seed-audio-1-0` (task 929395fb) | Made for this project | SJinn |
| `bando.mp3` | The town crier: "¡Oíd, oíd! Por mandado del señor gobernador se hace saber a todos los vecinos de esta ciudad.", made with SJinn `seed-audio-1-0` (task 2727a881), words checked by transcription | Made for this project | SJinn |
| `murmur_1.mp3` | [Flea market in the rain.ogg](https://commons.wikimedia.org/wiki/File:Flea_market_in_the_rain.ogg) (PDsounds), 45 s from 1:00, the market's murmur, looped | Public domain | stephan |

The sea (swell and breaking waves), the rain's hiss, the rigging's creak and the guns of a ship's salute are made in code in `static/ambience.js`; they have no file.
