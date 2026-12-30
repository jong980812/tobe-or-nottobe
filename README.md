# tobe-or-nottobe

Project page for "To Be or Not To Be? Diagnosing and Mitigating Absence Bias in Video World Models".

Jongseo Lee, Hyuntak Lee, Jinwoo Choi (Kyung Hee University)

The page is one static file, `index.html`, plus the typeface in `fonts/` and the clips in `videos/`. Open `index.html` in a browser to preview.

`index.html` is generated. The hero lives in `drafts/hero.html`, the sections below it in `drafts/build_drafts.py`.
After editing either, rebuild from the repo root:

    python3 drafts/build_drafts.py drafts/hero.html drafts index.html

The clips in `videos/` are cut from the downloaded samples in `real_data/` (which is not in the repository) by `drafts/make_clips.sh`.
Each clip is an `.mp4` with a `.jpg` poster of the same name. A sample with two futures gives three clips:
`*_ctx` (context), `*_pos` (possible future) and `*_imp` (impossible future).
To swap in another sample, change the file names in `drafts/make_clips.sh` and run it from the repo root:

    zsh drafts/make_clips.sh
