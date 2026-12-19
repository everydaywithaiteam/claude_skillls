# Background music

One track loops under the whole video through `set_background_music`, and it is included in exports. Sam chose music on 2026-12-19 by listening to test copies in Tella.

## Long-form

- **Default track:** Tella's built-in **Chill House Screenbeat** (`presetId: chill-house-screenbeat`, Energetic). Sam picked it because the videos are mostly talking head, and a more energetic bed keeps them moving.
- **Volume:** 0.10. That keeps it under Sam's voice, and he approved it on the test copy.
- **Also approved:** Focus Lo-Fi Flow (`focus-lo-fi-flow`) and Vinyl Memories (`vinyl-memories`). Use one of these when Sam asks for a calmer video, or to vary from video to video.
- Sam's YouTube Audio Library tracks (below) can be used for long-form too.

## Shorts

- Sam didn't like any of Tella's built-in tracks for Shorts: Bright Startup Energy, Modern Tech Pulse and Playful Product Walkthrough were rejected.
- Use a track from his YouTube Audio Library set (below). **Default track: not picked yet.** Until Sam names one, ask him which to use. Don't choose one yourself.
- **Volume:** 0.14 to start, a little louder than long-form.

## Sam's YouTube Audio Library tracks

The files are in `~/Desktop/Everyday With AI/sound tracks/youtube/`. They were uploaded to Tella on 2026-12-19. Pass a `sourceId` to `set_background_music` with a matching `name`, and there's nothing to upload again. If a source ID ever fails, upload the file again: `create_source` (`kind: audio`, duration from `ffprobe`), PUT the bytes to the URL, then use the new ID.

| Track | Length | Tella sourceId |
|---|---|---|
| Corbyn Kites - Instant Crush | 1:57 | `su_cmxuvr0lq000802kl98vjekj1` |
| Dyalla - Bodega Cat (Loop) | 0:21 (loop) | `su_cmxuvr16m000902kl17klgohf` |
| Matt Harris - Strange Stuff | 1:48 | `su_cmxuvr28v000a02klczbr4691` |
| Musics For everyday - Happy Beach Music | 5:26 | `su_cmxuvr3b4000q02mieho04jja` |
| Nico Staf - Sunny Travel | 2:28 | `su_cmxuvr4b4000r02miekz45e5f` |
| Ofshane - Meet & Fun! | 2:08 | `su_cmxuvr5g7000s02mi88hs13bb` |
| Patrick Patrikios - Feels | 2:32 | `su_cmxuvr6op000t02mig6vrg0z3` |
| Patrick Patrikios - Glory Be | 2:33 | `su_cmxuvr7z9001m02mi7wl1fscm` |
| Silent Partner - Space Walk | 2:16 | `su_cmxuvr936001r02mi22qu7kpn` |
| Vibe Tracks - Alternate | 2:53 | `su_cmxuvrabz000402nxdlpv5j4q` |
| Vibe Tracks - Beat Your Competition | 2:54 | `su_cmxuvrbni000008lbc5ro9b6i` |
| Vibe Tracks - Fun | 2:43 | `su_cmxuvrcmk000902nx7zj2dvm2` |
| Vibe Tracks - Invisible | 3:48 | `su_cmxuvrdsy000h02nx82ue5t9b` |
| Vibe Tracks - Universal | 4:08 | `su_cmxuvrehh000m02nx7ebo1gp0` |

If Sam adds new files to the folder, upload them and add a row here.

## Steps

1. Set the track after cleanup and cuts, so the length is final: `set_background_music` with the `presetId` or `sourceId`, a `name` and the volume above.
2. When cutting on the beat is useful (a Short's punch-ins, a montage), use `get_music_beats` with the `videoId` to line up hard cuts or phrase pop-ins with `downbeatsMs`. Don't move a cut off a sentence boundary to hit a beat.
3. Music can't be heard from here. In the report, say which track and volume were set, and that Sam should listen once to check it doesn't compete with his voice.
4. YouTube Audio Library tracks marked "attribution required" need a credit line in the description. Tell `ewai-publish-video` the track name so it can add the credit.
