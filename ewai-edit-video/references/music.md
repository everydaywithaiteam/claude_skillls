# Background music

One track loops under the whole video through `set_background_music`, and it is included in exports. Sam chose music on 2026-12-19 by listening to test copies in Tella.

## Long-form

- **Default track:** Tella's built-in **Chill House Screenbeat** (`presetId: chill-house-screenbeat`, Energetic) at volume **0.10**. Sam picked it because the videos are mostly talking head, and a more energetic bed keeps them moving.
- **Also approved:** the Tella tracks Focus Lo-Fi Flow (`focus-lo-fi-flow`) and Vinyl Memories (`vinyl-memories`) at 0.10, and Sam's YouTube tracks below at their "Long-form volume". Use these to vary from video to video, or when Sam asks for a different mood. Keep to the same tiers as for Shorts.

## Shorts

- Sam rejected Tella's built-in tracks for Shorts (Bright Startup Energy, Modern Tech Pulse, Playful Product Walkthrough). Use his YouTube tracks below.
- **Default track:** Beat Your Competition. Rotate through tier 1 so back-to-back Shorts don't share a track.
- **Volume:** the track's "Short volume" in the table below.

## Sam's YouTube Audio Library tracks

The files are in `~/Desktop/Everyday With AI/sound tracks/youtube/`. They were uploaded to Tella on 2026-12-19. Pass a `sourceId` to `set_background_music` with a matching `name`, and there's nothing to upload again. If a source ID ever fails, upload the file again: `create_source` (`kind: audio`, duration from `ffprobe`), PUT the bytes to the URL, then use the new ID.

The tracks were mastered at very different loudness (−7.5 to −16.1 LUFS), so each one has its own volume. Each volume makes the track as loud as a −14 LUFS track would be at the base level: `volume = base × 10^((−14 − LUFS)/20)`, where the base is 0.14 for Shorts and 0.10 for long-form. For a new track, measure LUFS with `ffmpeg -i <file> -af ebur128 -f null -`.

The tiers come from measurements (tempo, how much of the track sits in the 300–3400 Hz speech range, how much the level swings) and Sam agreed with them after listening on 2026-12-19.

| Tier | Track | Length | Tella sourceId | LUFS | Short volume | Long-form volume | Notes |
|---|---|---|---|---|---|---|---|
| 1 | Vibe Tracks - Beat Your Competition | 2:54 | `su_cmxuvrbni000008lbc5ro9b6i` | −9.2 | 0.081 | 0.058 | 129 BPM, steady, stays clear of the voice |
| 1 | Vibe Tracks - Alternate | 2:53 | `su_cmxuvrabz000402nxdlpv5j4q` | −8.7 | 0.076 | 0.054 | 129 BPM, stays clear of the voice |
| 1 | Nico Staf - Sunny Travel | 2:28 | `su_cmxuvr4b4000r02miekz45e5f` | −10.6 | 0.095 | 0.068 | 99 BPM, steady, a bit relaxed |
| 1 | Vibe Tracks - Fun | 2:43 | `su_cmxuvrcmk000902nx7zj2dvm2` | −10.1 | 0.089 | 0.064 | 92 BPM, very steady |
| 2 | Corbyn Kites - Instant Crush | 1:57 | `su_cmxuvr0lq000802kl98vjekj1` | −7.5 | 0.066 | 0.047 | 135 BPM, energetic |
| 2 | Ofshane - Meet & Fun! | 2:08 | `su_cmxuvr5g7000s02mi88hs13bb` | −11.3 | 0.103 | 0.074 | Big level swings |
| 2 | Musics For everyday - Happy Beach Music | 5:26 | `su_cmxuvr3b4000q02mieho04jja` | −13.3 | 0.129 | 0.092 | Big level swings |
| 2 | Vibe Tracks - Invisible | 3:48 | `su_cmxuvrdsy000h02nx82ue5t9b` | −10.4 | 0.093 | 0.066 | Some energy in the voice range |
| 2 | Dyalla - Bodega Cat (Loop) | 0:21 | `su_cmxuvr16m000902kl17klgohf` | −14.7 | 0.152 | 0.109 | 21 s loop, repeats often |
| 3 | Matt Harris - Strange Stuff | 1:48 | `su_cmxuvr28v000a02klczbr4691` | −16.1 | 0.178 | 0.127 | 81 BPM, slow, big swings |
| 3 | Patrick Patrikios - Glory Be | 2:33 | `su_cmxuvr7z9001m02mi7wl1fscm` | −13.6 | 0.134 | 0.096 | 74 BPM, slow, very uneven |
| 3 | Silent Partner - Space Walk | 2:16 | `su_cmxuvr936001r02mi22qu7kpn` | −9.7 | 0.085 | 0.061 | Clashes with the voice (53% in speech range) |
| 3 | Vibe Tracks - Universal | 4:08 | `su_cmxuvrehh000m02nx7ebo1gp0` | −10.3 | 0.091 | 0.065 | Clashes with the voice (39% in speech range) |

- **Tier 1:** use these first.
- **Tier 2:** fine for variety.
- **Tier 3:** only if Sam asks for one by name.
- **Rejected:** Patrick Patrikios - Feels (Sam didn't like it, 2026-12-19). Don't use it.

If Sam adds new files to the folder, upload them and add a row here.

## Steps

1. Set the track after cleanup and cuts, so the length is final: `set_background_music` with the `presetId` or `sourceId`, a `name` and the volume above.
2. When cutting on the beat is useful (a Short's punch-ins, a montage), use `get_music_beats` with the `videoId` to line up hard cuts or phrase pop-ins with `downbeatsMs`. Don't move a cut off a sentence boundary to hit a beat.
3. Music can't be heard from here. In the report, say which track and volume were set, and that Sam should listen once to check it doesn't compete with his voice.
4. YouTube Audio Library tracks marked "attribution required" need a credit line in the description. Tell `ewai-publish-video` the track name so it can add the credit.
