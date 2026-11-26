# Walkthrough voice-over: 6 short recordings

Record each part as its own file with **Windows Sound Recorder** (Start → "Sound Recorder").
Speak calmly; a pause or a restart is fine, because each clip is trimmed and the video stretches to fit your voice.
Save them as `1.m4a` … `6.m4a` in `D:\Projects\tenx\heritage-short\walkthrough\voice\`
(Sound Recorder saves to `Documents\Sound Recordings`: rename and move them, or just tell Claude where they are.)

Total ≈ 4 minutes of speaking.

---

**1. Intro** (≈20 s, over the film opening + title)
> Hi, I'm Muhidin. This is *The Open Door*, a seventy-nine-second film about how guests came to our house when I was young, and the Ethiopian hospitality I grew up with. It's narrated in Amharic with English subtitles, and it's made with AI. But the film isn't really the point here. The pipeline that makes it, from one file, is.

**2. Architecture** (≈45 s, over the five-stage diagram)
> Everything starts from one file, storyboard dot JSON. It has ten shots, and each one has a reason, a keyframe prompt, a motion prompt, the Amharic narration and the English subtitle. It's checked against a JSON schema before any model is called.
> Five stages read it. Narration uses Addis AI's Amharic voice. Keyframes are Nano Banana Pro edits. The moving shots are Gemini Omni, image to video. The score is Lyria. And the assembly is FFmpeg: it ducks the music under the voice, burns in the subtitles and exports both formats.
> Every output is cached by a hash of its inputs, and every model call is one line in runs dot JSONL. So if I change one line, only that piece is made again.

**3. The problem** (≈25 s, over the old, inconsistent keyframes)
> The hardest problem was continuity. My first keyframes each looked fine on their own, but together they broke. The house changed, the majlis changed, my mother's clothes changed, and one shot even grew a second door. The reason was that every shot asked the model to imagine the room again from scratch.

**4. The fix** (≈40 s, over the plate chain)
> So I stopped generating rooms, and started editing one. I made a master plate, our room with the door open. Then a second plate with everyone in fixed seats. Every shot is an edit of that seated plate, adding only the boy and the action. A short continuity bible fixes the clothes, the props and the seating. The result is the same room in all ten shots. It's the one decision I'd keep for any AI film with more than one shot.

**5. Live demo** (≈60 s, over the screen recording)
> Now I'll show that only what changes is regenerated. I change one line, shot nine, from "ours stayed" to "only ours stayed". Then I run the whole pipeline with one command.
> …While it runs: the narration for shot nine is a new call to Addis AI. Everything else, the other nine voice lines, the keyframes, the video clips and the music, comes from the cache.
> And here's the log. One new model call, for the line I changed. Everything else is a cache hit. The assembly always runs again, because it re-cuts the film, but no model makes anything twice.

**6. What I learned** (≈35 s, over the audience slide and the ending)
> My audience changed the film. Two listeners found the voice a bit slow, and a YouTube viewer called it sluggish, so I sped up the narration and shortened the pauses. Another viewer wished it was made with my own hands, which is fair. Next time I'd record my own voice and draw the faces, and use AI only for motion and assembly. Everything I tried and broke is in the experiments and failures logs in the repo. Thank you for watching.
