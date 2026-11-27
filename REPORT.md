# Report: The Heritage Short

## What I set out to make, and for whom
A 71-second film (including a 3-second end card) about family love and the lessons I learned from my parents: how my mother's readiness to help anyone in need and my father's calm in hard times shaped how I see love and difficulty. I made it first for my parents and close family, who watch on a phone, so it is vertical first (9:16) and also exported horizontal (16:9). It is narrated in English with English subtitles; the story was first written in Amharic.

## What I learned from my audience
I posted the film on LinkedIn and sent it to friends and teammates. One teammate said it was good and told me to add background music, which I had not worked on yet, so I started on it (this is why the score became my hardest problem). Another said good work, keep it up. The others reacted with emojis, which I take as support, not evidence.
The lesson: sending a link and waiting gives politeness, not insight. Next time I would ask specific questions and watch a person view the film instead. I have not yet run a structured second test with three people, and I say so plainly.

## Hardest problem and how I solved it
The score. ACE-Step failed on the Hugging Face demo ("model not initialized"), acemusic.ai asked for an upgrade, Colab had no free GPU, and the Kaggle queue never reached my notebook. I spent most of a day on it.
I then wrote my own generator (`make_score.py`: chord pads and a soft arpeggio in numpy) with three presets, listened to all three at the same seed, and chose calm, because the story is calm and the music must not compete with the voice. It is also reproducible and cacheable. This is an algorithmic score, not an AI model, and I say so plainly.
Evidence: FAILURES.md F1, EXPERIMENTS.md E1.

## A suggested practice that beat my instinct
A JSON contract with hash-based caching. My instinct was to rerun scripts by hand. With the contract I could change one shot and see everything else skipped: a re-run took seconds, against about 3 minutes of generation the first time. Evidence: ARCHITECTURE.md and `runs.jsonl`.

## A suggested practice that did not work for me
Using free GPUs (Kaggle and Colab) for Wan 2.2 and ACE-Step. I never got a GPU session: Colab said "No backend with GPU available", and Kaggle's queue went from position 907 to 842 without starting. So I used Ken Burns moves and a coded score. Evidence: FAILURES.md F1 and F2.

## Ceiling work
Modest: an original score made in code (zero cost, reproducible) and a three-way comparison of presets. I did not add another language or a benchmark.

## What I would build next
Real Wan 2.2 clips for key shots, real ACE-Step music on a GPU, an Amharic-narrated version checked by a native speaker, seeds logged for keyframes, and a proper second user test.