# Keyframes in Nano Banana (Gemini app) — v2

Every interior shot is an **edit** of one room, so the house, the majlis and the door cannot change.
The chain: `room_window.jpg` → **plate** (empty room, door open) → **plate_seated** (5 people in their seats) → each shot.

How to run each step:
- **Start a new chat** for every image.
- Attach the files **in the listed order**. The prompts name each image by number and by content.
- Make 2–3 versions. Keep the one that passes the checks under the prompt and in `refs/BIBLE.md`.
- Save the result under the file name given (as `.jpg` or `.png`).

---

## Step 0. `refs/plate.jpg` — the empty room, door open (also shot s01)
Attach: 1 `refs/room_window.jpg` (the empty living room), 2 `refs/props.jpg` (props sheet)

> Edit image 1 (the empty living room). The wooden front door at the right end of the back wall is hinged on its right edge; keep its frame, hinges and handle. Swing that same door open inwards until the door leaf rests against the right-hand wall, so the whole doorway is clear. Through the doorway: a raised wooden threshold and a sunlit packed-dirt courtyard with a few tufts of grass, and a patch of warm daylight falls on the floor just inside. The rest of the back wall is plain mud plaster with no opening of any kind. Replace each of the six cups on the tray with a tiny white handleless cup shaped like a small bowl, with a small green-and-red painted pattern like the cup in image 2 (props sheet), each on its own small saucer, empty and clean. No cup has a handle. The jebena does not steam; only a thin wisp of incense smoke rises beside the stove. Change nothing else: same camera position, framing, walls, window, carpet, grass, majlis seat pads, pillows, yellow bolsters, carved tray-table, black clay jebena and charcoal stove, same hand-drawn storybook style. No people. This is the only door in the room. Keep the exact frame and aspect ratio of image 1.

**Check:** one door only, standing open on the right; the window on the left; tiny handleless cups; nothing has moved.

## Step 0b. `refs/plate_seated.jpg` — everyone in their seat (base for the crowd shots)
Attach: 1 `refs/plate.jpg` (the living room), 2 `refs/woman.jpg` (sheet of the mother in a cream headscarf), 3 `refs/guests_side.jpg` (sheet of four seated guests)

> Edit image 1 (the living room). Keep the room exactly as it is: same camera position, mud-plaster walls, the window on the left wall, the single wooden front door at the right end of the back wall standing wide open, the same majlis seat pads, patterned pillows and yellow bolsters, the same red-and-cream carpet with scattered grass, the same carved tray-table, cups, black clay jebena and stove. Only add people.
> Image 2 is a character sheet showing ONE woman several times; image 3 is a character sheet showing FOUR people. Draw each person exactly once. Copy only faces and clothes; ignore the sheets' plain backgrounds and their straw mats and beige cushions. Nobody sits on a loose cushion or mat on the carpet: everyone sits on the room's own majlis seat pads along the walls, cross-legged, backs against the pillows, facing into the room, barefoot.
> Seats: the mother from image 2 — cream headscarf with a small maroon pattern, long muted slate-blue dress, silver ring; she is the only person in a cream headscarf — sits on the left-wall seat pad at its front edge, directly behind the jebena and stove, facing right into the room, with the carved tray-table in front of her knees. On the back-wall majlis, from image 3: on the blue-striped seat pad (left), the man in the white jalabiya and white embroidered cap at its left end next to the yellow bolster, and the old man with a bare grey head, grey beard and cream shawl over grey clothes at its right end; on the red patterned seat pad (right, nearest the door), the woman in the green dress and orange headscarf, then the woman in the bright royal-blue dress and purple headscarf beside the yellow bolster by the door. Exactly five people. Just outside the open doorway, a neat row of shoes sits on the threshold.
> Do not add, remove, move or restyle any cushion, furniture, door or window. Keep the exact frame and aspect ratio of image 1.

**Check:** five people, each once; all sitting on the majlis, not on the carpet; the mother in the cream scarf by the jebena; nobody has shoes on.

---

## s02. `inputs/keyframes/s02.jpg` — the mother lights the coals
Attach: 1 `refs/plate.jpg` (the living room), 2 `refs/woman.jpg` (sheet of the mother)

> Edit image 1 (the living room). Keep the room exactly as it is: same camera position, walls, the window on the left wall, the single front door at the right end of the back wall standing wide open, the same majlis seat pads, pillows and bolsters, carpet, carved tray-table, cups, black clay jebena and stove. Only add one person.
> Image 2 is a character sheet showing ONE woman several times: draw her exactly once, copying only her face and clothes and ignoring the sheet's background and straw mat. She wears a cream headscarf with a small maroon pattern, a long muted slate-blue dress and a silver ring, and she is barefoot. She sits cross-legged on the left-wall seat pad at its front edge, directly behind the jebena and stove, leaning forward and fanning the glowing coals with a small woven straw fan. Thin smoke rises from the stove and drifts towards the window. She is the only person in the picture.
> Do not add, remove, move or restyle any cushion, furniture, door or window. Keep the exact frame and aspect ratio of image 1.

## s04. `inputs/keyframes/s04.jpg` — the boy brings the popcorn
Attach: 1 `refs/plate_seated.jpg` (the living room with five seated people), 2 `refs/boy.jpg` (sheet of the boy)

> Edit image 1. Keep the room and all five seated people exactly as they are: same seats, same clothes, same camera, the front door wide open. Image 2 is a character sheet showing ONE boy several times: draw him exactly once, copying only his face and clothes (blue long-sleeved shirt, brown trousers, barefoot) and ignoring the sheet's background and rug. Add the boy in the middle of the carpet, between the tray-table and the back-wall guests, walking away from the camera towards them, seen from behind, carrying a round woven basket heaped with popcorn in both hands. The guests on the back wall smile at him. Warm afternoon sun from the window and the open door falls across the carpet. Exactly six people in total.
> Do not add, remove, move or restyle any person, cushion, furniture, door or window. Keep the exact frame and aspect ratio of image 1.

## s05. `inputs/keyframes/s05.jpg` — the first cup is poured
Attach: 1 `refs/plate_seated.jpg` (the living room with five seated people), 2 `refs/boy.jpg` (sheet of the boy)

> Edit image 1 and keep its camera and framing. Keep the room and all five seated people exactly as they are. The mother in the cream headscarf, still sitting on the left-wall seat pad behind the tray-table, has lifted the black clay jebena from the stove (round black belly, long narrow neck with a straw stopper, a handle from neck to belly, a short spout on the side of the belly) and holds it by its handle, tilted, with the spout directly above the opening of one tiny handleless cup on the tray. A thin brown stream falls from the spout straight into that cup; the tray and the saucers stay dry. The stove keeps glowing coals. Image 2 is a character sheet showing ONE boy: add him once, sitting cross-legged on the same left-wall seat pad close beside his mother, on the side towards the back corner, watching the pour. The guests on the back wall go on talking. Exactly six people in total.
> Do not add, remove, move or restyle any person, cushion, furniture, door or window. Keep the exact frame and aspect ratio of image 1.

*(The close-up comes from the camera move in the shot stage, not from the image.)*

## s06. `inputs/keyframes/s06.jpg` — the eldest is served first
Attach: 1 `refs/plate_seated.jpg`, 2 `refs/boy.jpg`

> Edit image 1. Keep the room and all five seated people exactly as they are, with the front door wide open. Image 2 is a character sheet showing ONE boy several times: draw him exactly once (blue long-sleeved shirt, brown trousers, barefoot), ignoring the sheet's background. The boy stands on the carpet just in front of the right end of the blue-striped back-wall seat pad, in side view facing right, bowing slightly, and offers the old man in the cream shawl one tiny handleless cup on its saucer, holding the saucer flat with both hands. The old man smiles and reaches out with his right hand to take it. The other four people watch, each with a tiny cup in front of them. Exactly six people in total.
> Do not add, remove, move or restyle any person, cushion, furniture, door or window. Keep the exact frame and aspect ratio of image 1.

## s07. `inputs/keyframes/s07.jpg` — everyone together
Attach: 1 `refs/plate_seated.jpg`, 2 `refs/boy.jpg`

> Edit image 1. Keep the room, all five people, their seats and their clothes exactly as they are (the mother keeps her cream headscarf with a maroon pattern and slate-blue dress), and keep the front door wide open. Change only their expressions and hands: everyone is laughing and talking, each holding a tiny handleless cup. Image 2 is a character sheet showing ONE boy: add him once, sitting cross-legged on the left-wall seat pad beside his mother, towards the back corner, also laughing. A round woven basket of popcorn sits on the carpet in front of the back-wall guests. Keep the lighting of image 1; only make the sunlight on the carpet slightly warmer. Exactly six people in total.
> Do not add, remove, move or restyle any person, cushion, furniture, door or window. Keep the exact frame and aspect ratio of image 1.

## s08. `inputs/keyframes/s08.jpg` — the father's dua over the third cup
Attach: 1 `refs/plate_seated.jpg`, 2 `refs/boy.jpg`

> Edit image 1. Keep the room and all five seated people exactly where they are, with the front door wide open. Image 2 is a character sheet showing ONE boy: add him once, sitting cross-legged on the left-wall seat pad beside his mother, towards the back corner. Everyone has set their cup down on its saucer. The man in the white jalabiya and white cap, on his back-wall seat at the left end, leads a dua: both hands raised in front of his chest, palms open and facing upward, side by side and slightly apart, not pressed together, eyes lowered. Everyone else raises both open palms the same way, heads slightly bowed. Change the light to soft golden evening light coming through the window and the open door. Exactly six people, all seated on the majlis, nobody on the carpet.
> Do not add, remove, move or restyle any person, cushion, furniture, door or window. Keep the exact frame and aspect ratio of image 1.

## s10. `inputs/keyframes/s10.jpg` — the door stays open
Attach: 1 `refs/plate_seated.jpg`, 2 `refs/boy.jpg`

> Edit image 1. Remove the old man in the cream shawl and the two women in the orange and purple headscarves; their seat pads are now empty. Keep the man in the white jalabiya and white cap, sitting relaxed at the left end of the blue-striped back-wall seat pad, and keep the mother in the cream headscarf on the left-wall seat pad. Image 2 is a character sheet showing ONE boy: add him once, sitting close beside his mother. The mother and the boy are turned towards the open front door at the back right, so we see them from behind at three-quarters: her cream headscarf and the back of his curly head face the camera. Her hand rests on his shoulder, and the empty woven popcorn basket lies on his lap. The front door at the right end of the back wall stays exactly as it is, wide open, with golden evening light pouring through it across the carpet; there is no other door or opening anywhere. The used cups are gathered on the tray. Only three pairs of shoes remain on the threshold outside the door. Exactly three people.
> Do not add, move or restyle any cushion, furniture, door or window. Keep the exact frame and aspect ratio of image 1.

---
s01 = `refs/plate.jpg`. s03 and s09 use `refs/shoes_full.jpg` and `refs/shoes_end.jpg`.
After saving, tell Claude. Each image is checked against `refs/BIBLE.md` before it goes into the film.
