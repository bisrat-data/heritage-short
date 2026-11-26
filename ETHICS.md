# Ethics: consent, licences, labelling

## Consent

The film is about my parents. No photo, real face or real voice of either parent is used or generated.
They appear only as AI-made illustrations of hands, objects and places, and I narrate in my own words with a standard TTS voice (no voice cloning).
I still asked for their consent.

| Person | Role in the film | How I asked | Their answer | Date | Proof |
|---|---|---|---|---|---|
| Mother | Subject of the story (not shown or voiced) | [FILL IN] | [FILL IN] | | [screenshot saved as consent/mother.png] |
| Father | Subject of the story (not shown or voiced) | [FILL IN] | [FILL IN] | | [screenshot saved as consent/father.png] |

Message I sent (Amharic, checked by a native speaker: [yes/no]):
> ውድ እናቴ እና አባቴ፣ ለምማርበት ፕሮግራም ስለ እናንተ እና ስለተማርኩት ነገር አጭር ፊልም እየሠራሁ ነው። ፊልሙ በ AI የተሠሩ ስዕሎችን ይጠቀማል፤ የእናንተን እውነተኛ ፊት ወይም ድምፅ አይጠቀምም። ፊልሙ በበይነመረብ ላይ ይለቀቃል። ይፈቅዱልኛል?

English: "Dear mother and father, for a programme I'm studying I am making a short film about you and what I learned from you. It uses AI-made illustrations and does not use your real faces or voices. It will be shared online. Do you agree?"

## Privacy

No full names or identifying details of my parents are in the narration, prompts or subtitles, because some online services may keep what is sent to them.

## Licences (check each one and write down what you found)

| Model or tool | Used for | Licence or terms | Checked on |
|---|---|---|---|
| Gemini 3.8 Flash TTS | narration | [FILL IN from Google's terms] | |
| FLUX.1 schnell (Cloudflare Workers AI) | keyframes | [FILL IN] | |
| FFmpeg | assembly | [FILL IN] | |
| ACE-Step 1.5 (when used) | music | MIT per its repository [verify] | |
| Wan 2.2 (if used) | moving shots | Apache 2.0 per its repository [verify] | |
| Addis AI (if used) | narration | [FILL IN from their terms] | |

## Labelling plan

- The film ends with an end card: "Made with AI".
- The public post is published with the platform's AI-content label switched on.
- Watermarks and provenance metadata added by the tools are left in place.

# Ethics
- **Consent:** no real person is shown or voiced. Images are illustrated, faces not shown. Narration uses Gemini's preset voice (Sulafat), not a cloned voice. The text is my own. The end card dedicates the film to my mother and father; no likeness or voice of them is used. [add: they know about the film, if true]
- **Licences:** FLUX.1 schnell (Apache 2.0, via Cloudflare Workers AI), Gemini TTS (Google API terms), score synthesised by my own code with numpy (BSD), FFmpeg (LGPL/GPL), Pillow (HPND). Generated outputs are mine to publish. [confirm FLUX schnell licence on its model page]
- **Labelling:** a 3 s end card "Made with AI", the platform AI label switched on when posting, and no stripping of provenance metadata.
- **Private data:** no private family details were sent to free endpoints beyond the story text in the narration.