# PadChat speech lab

**Start with the [real WoW arena comparison](ARENA.md).** Run `python arena.py` for an immediate offline comparison of four configurations on 23 player calls and eight game-only clips. The older synthetic, audiobook and command experiments are separate.

This research branch keeps the benchmark separate from the addon. [View the results table](summary.csv) or run the four replay commands below to build PadChat-results.html. Open it directly in a browser. The report is self-contained. Its filters show each reference, transcript and proposed edit. No game, login or microphone is required. The lab is separate from PadChat and makes no changes to the game or companion.

## Reproduce the analysis

Clone the branch and enter the lab directory. Any recent Python 3 installation can replay the saved scores without additional packages.

    git clone -b lab/speech-benchmark --single-branch https://github.com/Rednutter/PadChat.git PadChatLab
    cd PadChatLab/lab

From that subfolder run the following. The included captures let you replay the scoring offline without the model. JiWER is used as an independent check when installed.

    python score.py
    python narrow.py
    python short_score.py
    python report.py

For a full fresh capture, copy the lab folder into a new empty directory outside the checkout first. Use PowerShell from that copy and run ./rerun.ps1. This requires Git, curl.exe, Python 3.14 with the py launcher, David and Zira desktop SAPI voices, and internet for the initial downloads. It creates three pinned source checkouts, a private Python environment and fixed data files in the parent directory. Use an empty parent directory. Allow several GB including dependencies and extracted data. It verifies model and corpus files against assets.json. The first capture replaces the included results so keep the original checkout. Model inference runs locally, with the Hugging Face client offline. Wall-clock times vary. The reference run used an i7-10700, Windows, Python 3.14, four inference threads per process, with some runs overlapping. Per-clip timings include contention and exclude loading, capture and the game handoff. They are unsuitable for performance comparisons.

For new recordings, after setup run python local_test.py private/labels.csv private/results.csv using the labenv Python. Supply 16-bit PCM WAVs in the ignored private folder and a UTF-8 CSV with file,profile,reference columns. Example row for a test you recorded with consent

    test.wav,Dungeon,Wait for the healer

Use General, Dungeon, Quest, Trade or Number. An empty reference marks a negative control. Enter the intended words before checking recognition. The output contains transcript text. Nothing is uploaded. Keep the files local. For a future evaluation use consenting speakers, separate development and blind speakers, real short calls and negatives, and record only the intended test prompts. Never collect guild or whisper audio incidentally.

## Design and limits

* Source [JEMPAS-FORGE/PadChat a7629fd](https://github.com/JEMPAS-FORGE/PadChat/tree/a7629fdff688871eaa23756f2535390b202f47b6) and [PR 4](https://github.com/JEMPAS-FORGE/PadChat/pull/4). Tested the final offline voice_worker.transcribe path, with default profile terms read from VoiceContextHints.cs and no saved custom words. Profiles are assigned by scenario. No proof of live routing or installer equivalence. Preview recognition, real microphones, controller timing, transport and chat delivery are outside this test.
* [SYSTRAN faster-distil-whisper-small.en](https://huggingface.co/Systran/faster-distil-whisper-small.en) at ef77d90526ccd62cde3808ee70626a01e5cf83e4 with CPU INT8. This is a pinned public model matching the intended model family. The installer binary was unavailable for byte comparison. The lab uses [faster-whisper](https://github.com/SYSTRAN/faster-whisper) 1.2.1, CTranslate2 4.8.2 and [JiWER](https://github.com/jitsi/jiwer) 4.0.0. No runtime dependencies are added to PadChat.
* Development and holdout each contain 46 distinct phrases from cases.psv. David voiced development, Zira voiced holdout. They are US English synthetic speakers. Each utterance has 200 ms leading and 150 ms trailing padding, then one clean run and one seeded 12 dB white noise run. Noise is synthetic, with SNR calculated over the padded signal. Six negative controls (silence and white noise) repeat in both groups. Only six unique controls. Scripted text is a target and a synthetic voice can mispronounce fantasy words. The two PadChat clips also run through the five original smoke checks. The fantasy clip uses a keyword check, never a whole-clip WER.
* Human short calls come from Pete Warden and Google's [Speech Commands](https://www.tensorflow.org/tutorials/audio/simple_audio) mini subset, CC BY 4.0, six clips per label and 48 distinct filename speaker IDs. Labels are intended commands. No human voice was synthesised from these clips. [Australian English Speech](https://huggingface.co/datasets/ablmontazer/australian-english-speech) by ablmontazer, LibriVox public-domain readings, shard 0, six 2–4 second clips per reader for three readers. Resampled to mono 16 kHz. Its labels were generated by a second Whisper model. Treat those differences as label disagreement only. See [credits](https://huggingface.co/datasets/ablmontazer/australian-english-speech/blob/main/CREDITS.md) and [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Downloads stay outside the distributed lab. Only scores, references, transcript text, input hashes and source IDs are included.
* WER = total substitutions, insertions and deletions divided by total reference words. Lower is better. Exact match requires zero edits. metrics.py normalises case, punctuation, selected numbers and DPS. Splitting a compound can count as two edits. Word scores are not guarantees of preserved intent. The paired bootstrap samples 46 phrase IDs with replacement 5,000 times, keeping noise variants together. It does not measure uncertainty across speakers.
* candidate.py was developed on David before reading the Zira results. The proposed filter changes final text, not acoustic inference. Rules see profile and transcript only. Test assumptions include correct profile selection and no player correction dictionary. narrow.py is a later exploration using additional context cues. It was designed after inspecting the holdout and counterexamples, so it has no independent validation. guards.py contains adversarial text examples, not an estimate of everyday risk. Neither filter is ready for automatic sending.
* compare_pr4.py checks which default prompts change, then repeats inference only on affected profiles. short.py tests one fixed prompt with known command labels and a separate set of synthetic calls and negative controls. The command experiment is exploratory, with label knowledge and repeated speakers. Assess it separately from the filters. JSONL captures store transcripts and PCM hashes. CSV files support per-example review. Individual rows for the keyword-only shipping clip must not be interpreted as full edit distances.

## Findings from the included run

Across the 46 held-out Zira phrases, each rendered clean and with noise, exact matches rose from 61 to 69 of 92. Word errors fell from 42 to 30 across 424 reference words. This is four distinct spelling fixes repeated twice. No synthetic held-out transcript got worse. The deliberately ambiguous ordinary-language examples exposed four unwanted edits out of 12, all avoided by the revised exploratory filter. New speakers and untouched natural conversations are required before automatic use.

The first version of PR #4 changed just the Trade prompt in the default profiles. It added raid after the first built-in suggestion failed to fit. On the noisy buying coarse stone example it gave buying core stone instead. The lab-only scoped.py variant retains the original stopping rule for built-in words and only skips ahead in supplied hints. It preserves every tested default prompt and still includes DPS and MC in the long custom vocabulary example. Three interleaved passes on the same clip all reproduced the difference (repeat.jsonl). This is one regression case, not three independent examples.

[The revised PR](https://github.com/JEMPAS-FORGE/PadChat/pull/4/commits/521ac3bf51ad93cc38e1076a3768f16c8056204d) matched the original worker on all 24 Trade cases plus five runs of the supplied WAVs and two additional repeats of the noisy example. See [the retest log](trade-retest.jsonl). Each row contains split, case index, condition, repeat index, original text and revised text. The older PR results in this lab describe commit 70e9f94.

The short prompt changed one of 48 human commands from wrong to correct. It left the 12 synthetic short calls at seven exact matches. There is no convincing general improvement in short calls yet. The narrow spelling experiment, the short prompt and the scoped PR 4 change are separate comparisons. Results cannot be added together.
