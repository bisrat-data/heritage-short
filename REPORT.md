# Report: The Heritage Short

## What I set out to make, and for whom
A 67-second film about family love and the lessons I learned from my parents and how their way of thinking
shaped how I see love and hard times. For [my family and cohort/friends]; they watch on a phone, so vertical first.

## What I learned from my audience
My teammates reacted with emojis and short praise. Hailemichael liked the background music; Yohans said it was good
and suggested trying a different version. [Add any specific answers from the second test.] The lesson: sending a link and waiting
gives politeness, not insight. Next time I would ask a specific question and watch someone view it.
[If true: that comment led me to compare three score versions.]

## Hardest problem and how I solved it
The score. ACE-Step failed on the Hugging Face demo ("model not initialized"), acemusic.ai (upgrade request), Kaggle and Colab,
and I spent most of a day on it. I wrote my own generator (`make_score.py`: chord pads and a soft arpeggio in numpy) with three presets,
listened to all three at the same seed, and chose calm because the story is calm and the music must not compete with the voice.
It also made the score reproducible and cacheable. Evidence: FAILURES.md F1, EXPERIMENTS.md E1.

## A suggested practice that beat my instinct
A JSON contract with hash-based caching. My instinct was to rerun scripts; the contract meant I could change one shot
and see everything else skipped (re-run in seconds versus about 3 minutes of generation). Evidence: ARCHITECTURE.md, `runs.jsonl`.

## A suggested practice that did not work for me
Free GPUs (Kaggle/Colab) for Wan and ACE-Step. The setup cost more time than it saved and never produced output, so I used
Ken Burns and a coded score. [Add the specific error you hit.]

## Ceiling work
Modest: an original score synthesised in code (0 cost, reproducible) and a three-way comparison. No extra language or benchmark.

## What I would build next
Wan 2.2 clips for key shots, an Amharic version tested with a native speaker, seeds logged for keyframes, and a proper second user test.