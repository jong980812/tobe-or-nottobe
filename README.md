# tobe-or-nottobe

Project page for "To Be or Not To Be? Diagnosing and Mitigating Absence Bias in Video World Models".

Jongseo Lee, Hyuntak Lee, Jinwoo Choi (Kyung Hee University)

The page is one static file, `index.html`, plus the typeface in `fonts/` and the clips in `videos/`. Open `index.html` in a browser to preview.

`index.html` is generated. The hero lives in `drafts/hero.html`, the sections below it in `drafts/build_drafts.py`.
After editing either, rebuild from the repo root:

    python3 drafts/build_drafts.py drafts/hero.html drafts index.html

The clips in `videos/` are cut from the side-by-side samples in `materials/` (which is not in the repository).
Each sample gives three files: `*_ctx.mp4` (context), `*_pos.mp4` (possible future) and `*_imp.mp4` (impossible future), each with a `.jpg` poster.
To swap in a better clip, replace those files and keep the names.
