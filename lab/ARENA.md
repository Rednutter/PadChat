# WoW Arena speech pilot

This is a developer benchmark only. It does not change the player experience. Run **python arena.py** from this directory with standard Python to score [the saved transcripts](arena.csv). No downloads are required for scoring.

## Findings

The standard Small English model made 12 fewer word edits across 113 reference words. That translated to only one extra exact call overall. The sample is too small and too concentrated in a single team to justify switching the shipped model.

| Source worker configuration | Word errors | Word error rate | Exact calls out of 23 | Game-only clips with words out of 8 |
|---|---:|---:|---:|---:|
| Distil Small English, general hints | 48 | 42.48% | 7 | 1 |
| Same model, arena glossary | 49 | 43.36% | 7 | 0 |
| Same model, general hints, voice detection off | 48 | 42.48% | 6 | 4 |
| Standard Small English, general hints | 36 | 31.86% | 8 | 1 |

Small English recovered a repeated rogue call and a DPS call, but it also returned empty text on a short call and mistook “sheep” for “cheap”. The arena glossary caused a repeated word on one clip. Disabling voice detection produced extra speech during game effects. Retain the existing voice detection and review path. Next test a different group of players on isolated microphones, including accented speech, with class names and action words scored separately.

[Eight paired timing checks](arena-timing.csv) on an i7-10700 gave median worker times of 1.80 s for the original and 2.08 s for Small English. The benchmark alternated model order and excluded an initial warm-up clip. The median paired penalty was 253 ms rounded to the nearest millisecond. Model weights grew from 332 MB to 484 MB. This excludes capture, game load, preview work, startup and delivery time. To repeat, use the --timing option after setup.

## Sources and method

The recordings are from Stanford University's How They Got Game Project, Preserving Virtual Worlds. The Internet Archive items [Arena 1](https://archive.org/details/WoW_Arena1), [Arena 2](https://archive.org/details/WoW_Arena2), [Arena 3](https://archive.org/details/WoW_Arena3) and [Arena 4](https://archive.org/details/WoW_Arena4) list [CC BY 3.0 US](https://creativecommons.org/licenses/by/3.0/us/). No audio or video is stored in this branch. The lab analyses the audio track of each 512 kbps MP4 derivative, resampled to mono 16 kHz. Input times are in seconds. Hashes refer to float32 PCM after signed 16-bit conversion. The script checks the media and clip hashes to detect drift.

The sample deliberately selects audible player calls and eight windows of game sound with no intended player speech. These recordings include music, compressed voice chat and in-game sounds. They do not simulate an isolated mic, and the four matches do not represent four independent speaker groups. Reference text was transcribed by ear for this pilot, without independent human verification. Two timestamps were adjusted after checking clip boundaries, and all variants were rerun on those exact clips. The glossary was designed after listening to the first two games. Treat all comparisons as exploratory.

The benchmark uses the pinned source worker and CPU INT8 with four threads. Each row has one reference and four outputs. The general profile uses the default companion glossary. The arena variant supplies the same list for every clip. The full variant disables the voice activity filter. The small variant changes only the model to [SYSTRAN faster-whisper-small.en](https://huggingface.co/Systran/faster-whisper-small.en). All four share the same normaliser in metrics.py. It ignores case and punctuation and expands selected numbers. Punctuation alone is not counted as speech. Game-only clips are excluded from WER. No post-transcription correction rules are used.

## Re-run from audio

Copy the lab directory into an otherwise empty directory outside your Git checkout. From that copy, on Windows with Python 3.14, Git and curl, run the commands below. Initial setup downloads about 870 MB of models and media plus dependencies and source. Skip these steps to replay only the saved results. Full runs use local files and never open the microphone.

    py -3.14 -m venv ../labenv
    ../labenv/Scripts/python.exe -m pip install -r requirements.txt
    ../labenv/Scripts/python.exe fetch.py --arena
    ../labenv/Scripts/python.exe arena.py --verify-audio
    ../labenv/Scripts/python.exe arena.py --run

The new transcripts go to arena-local.csv. The reference capture remains unchanged.
