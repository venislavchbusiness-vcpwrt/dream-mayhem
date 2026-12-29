# Dream Mayhem: read this first

A 2D arena shooter for phones, played sideways in the browser. Live at https://venislavchbusiness-vcpwrt.github.io/dream-mayhem/
One page, no framework, no server. The owner is not a programmer: talk to him in plain words, keep replies short enough for a phone, and say honestly what was tested and what wasn't.

## Hard rules: he decides, you suggest
1. He says what gets built and how it plays. You do that, and only that.
2. Something he said, or a number you told him and he let stand, is decided. Never change it on your own, not even because the old game did it differently, a test looks better or you have a better idea.
3. A better idea is a suggestion: one line, then wait for his yes. No yes, no change.
4. If the work can't be done the way he said, stop and tell him before doing it another way.
5. Nothing goes live until he says so. New things go on the test page first.
6. Every report says plainly if anything about how the game plays is different, also small things.
(28 December: the toxic was agreed at 12 % a second and got changed to instant death without asking. That must not happen again.)

## The loop
1. Change files in `dev/`. **Never edit `index.html` in the root by hand**: it is built from `dev/src`.
2. `python3 dev/build.py`
3. Test (below).
4. `sh dev/publish.sh "what changed"` saves to `main` and updates the live page (branch `gh-pages`). It shows up within about 10 minutes. Everybody has to close the game fully and open it again. Players on different versions should not play together.

If a push is refused, the Claude GitHub App has no access to this project: github.com/apps/claude/installations/select_target, pick the account, add dream-mayhem, Save.
`sh dev/trial.sh "what is new"` puts the game on a page of its own, https://venislavchbusiness-vcpwrt.github.io/dream-mayhem/test/, for him to play before it goes live. The live game is not touched; `publish.sh` takes the test page away again.
Work on a branch or test locally first when a change is big. `gh-pages` holds only the game, nothing from `dev/`.

## What the owner wants (keep to this)
- **The feel is right. Don't touch run speed, jumps, gravity, dash or the guns' numbers** unless he asks. He said it "feels exactly like I remember". That includes how the bodies move: springs, lean, hips dipping over the standing leg, blended steps, bent knees on landing, recoil. When the 3D mercs first came without that, he felt it at once ("doesn't feel like the same game"). `cfc1ab8` is the version he loved: check against it with `dev/test/phone/feel.py` after touching any merc or pose.
- Not chaotic, not too fast. Challenging but manageable. Slow, long strides, no fast little legs.
- **No auto-aim.** The shot goes where the thumb points.
- Big buttons with clear gaps. A press on jump must never shoot. Jump and shoot are on the right, arrows on the left.
- An aimed special (hook, rocket and so on), and the bow, rifle and shotgun, can be called off: thumb back inside the button's circle, let go (`backOut` in `game.js`). No cross or text for it, he does not want that. A plain tap still fires straight ahead. **The hook is the exception: it can't be called off.** Tap or drag, it always flies when the thumb lets go. We tried needing a drag for it and he asked for the first version back, so don't bring that up again.
- All mercs heal once they stop fighting for 3 seconds.
- The mercs are even with each other, but each is strong in his own area.
- Everything unlocked, no paying to win. Fight noises are fine. The painted red barrels are only decoration, and that is fine.
- Bots: he likes them harder, but never by cheating. No extra health, damage or speed: they think quicker (`wit`), run for cover, or turn and fight when caught (`a.hide`, `a.idle` in `bot`). Easy bots shoot badly but are not slow in the head. They must look like players with a goal: stay on a target and finish the wounded, run from cover to cover when a longer gun has them in sight (`sniped`, `COVER`, `a.cs`), jump away from a loaded shot (`a.dg`), give up on a way that does not work (`a.want`, `a.no`), take another way when they hardly move (`a.sp0`, `a.det`), make up their mind when strafing (`a.md`). He noticed them hopping on one spot: `node hop.js 14 2` must stay near 2 % of the time.
- Deathmatch is the main mode, then king of the hill.
- Our own look, names, sounds, music and arena. The rules are modelled on a discontinued arena shooter he used to play. Never add that game's art, sounds, names, maps or code.
- The mercs are Borsuk, Yastreb, Kuker, Panela, Iskra, Samodiva. Never name one Veni or Icko.

- Arenas: more of them, each made for one way to fight, like the maps in CS, and all of them on the core we have: same size, speed and rules. No gimmicks. He sent the old game's files and videos on 24 and 25 December (his uploads): look there first for how something played, then build our own layout.

- Menus should feel like a game, not a form. The arena choice is a screen of its own with big pictures, like a fighting game (`arenas`, `ABOUT` in `game.js`, `img/t0..`, made by `dev/art/thumbs.py`), reached from the menu and from the result screen. Tips before a fight (`TIP`) only show when they fit your merc and arena.

## Where things are
- `MAPS` in `rules.js` is the list of arenas (blue half only, mirrored). 0 the plant, all-round. 1 Toxic, for close fights: walls cut the long views and the low ground is toxic and burns 25 % of full health a second, dead in 4 seconds (his choice on 29 December, it was 12; the old game had about the same, and one platform in the middle going side to side over it, 5 s each way, with an orb on it); if it finishes you, whoever hit you in the last 5 seconds gets the kill. The moving platform (`lift` in `MAPS`, `LIFT`, `lift()`): low over the toxic in the middle, 5 s each way, 3 orbs on it, carries whoever stands on it; every phone moves it by itself, the friend follows the host's clock (`l` in the snapshot). `setMap` switches, `POOL` is the toxic, `SURF[i].bad` ground bots must not use, `PIT` is there a fan. Toxic is inside a laboratory, never open sky (he asked for it, the old one was a lab): `lab0.jpg` the far wall, `lab1.webp` glass tubes with our own beasts, pillars and desks (`dev/art/lab.c`, `bake_lab.py`), a ceiling in the b pictures, no snow. Keep the back dark so the fighters stand out. He found the first layout scrunched up: six blocks came out, nothing hangs over the middle. Pictures: `img/a0..9` and `b0..9` (`dev/art/toxic.c`, `sh dev/art/make.sh toxic`, `lab`). `node arenas.js 60` measures how open an arena is and who wins there, `phone/arenas.py` the menu, the look and two phones.
- 2 Panelki (live since 29 December): the long shooters' arena, thought out like Dust 2 with an AWP, the reverse of Toxic: shooters must be better here, Kuker and the big ones at a disadvantage (29 December: "a natural terrain advantage", and "more fire power the longer it is"). The ground does it: high open nests over the street, further up than flames, shotguns and the minigun reach, a building on each home roof so nobody comes up hidden from below, and steps up that the shooter can see. **No damage tricks**: he felt it as "programmed for somebody to win because somebody said so" (29 December), so far shots do not hit harder and nobody's bullets get weaker here. The terrain and the view alone must favour the shooters, and they do (kills per death about 1.1 to 1.3 against 0.85 to 1.05). He wants no huge advantages: everybody about 40 to 60 % in `node arenabalance.js 100 2`. The concrete steps at 1010 and 1590 and the boxes stop shots, that is what keeps the short guns in the game. Never a box under a step: once nobody could walk through the street (46 px gap), `node walk.js` finds that. Last measured: Yastreb 62, Samodiva 63, Borsuk 55, Kuker 46, Panela 42, Iskra 31 (she is the open point, only with ground, if he asks). A low roof under each nest gives the short guns a covered stretch, Iskra needs it most; keep it at 700 or lower, from 690 a double jump almost reaches the nest. The first version had solid nests with the way up behind: the shooter saw a big one for under a second. He could not see anybody with the normal camera (29 December), so here the camera is further out. At 1.4x he felt "float like on the moon": a jump takes the same time but covers less screen. So `view` is 1.2, `ahead` looks 200 px ahead instead (you see 912 px ahead either way), the camera never zooms while you play and does not move because you aim: he found the zoom and then the slide distracting. It turns only after you have faced the other way for half a second (`camD`, `camT` in `follow`), `sight` is for the bots, and `reach` lets the sniper's bullet fly 900 px instead of 547. `phone/view.py` takes the pictures. Mid doors, low boxes, cover, no goal objects: he refused a bell, an antenna and a core. `long` makes bot archers and snipers keep away and fall back. Sunset over panel blocks: `dusk.jpg`, `city.webp`, `c0..9` (`dev/art/blocks.c`, `bake_blocks.py`, `make.sh blocks`). A new arena also needs `TILES`, `MORE`, `ABOUT` in `game.js`, a line in `thumbs.py` and a case in `frame`.
- `dev/src/rules.js` the game itself, 60 steps a second, no drawing: mercs (`CLS`), perks (`PERK`), abilities (`ABIL`), sentries (`SENT`, `SHPS`), orb powers (`POW`), arena (`R`, `PICK`), damage, bots (`bot`, `BE` how well each merc is played, `SK` skill per difficulty), `tick`. Runs in node, so tests are fast.
- `dev/src/game.js` everything you see and touch: `frame` draws, `events` turns rule events into sounds and effects, `arc` is the aim preview, `hud`, `pads` and `slots` are the buttons, `readInput` the thumbs, `netInit` to `guestSend` online play, `netUI` the "Play together" screen, `sharp` lowers sharpness on slow phones, `loop` runs it all. `lead` draws real in-between pictures on 90 and 120 Hz screens, `beat` evens out the clock, `warmUp` hands the merc sheets to the graphics chip in the menu. He wants it smooth as butter: check `smooth.py` after touching any of this.
- `dev/src/art.js` draws the mercs (`anim` = springs and timing, `drawMerc` = picks a picture for the legs and one for the upper body) and all icons (`icon0`). `tipOf` in `game.js` is where the gun ends in the picture: flashes and shots start there and fly straight to where they really go (`ease`), the rules don't know about it.
- `dev/src/link.js` connects phones by a link. It gives the game a "room": `presence` (your state, sent whole), `onPeers`, `join`. First straight from phone to phone (WebRTC). Backup: two free public MQTT relays, encrypted with a key made from the code in the link. Those are test services without guarantees, fine for a few friends only.
- `dev/src/page.html` menu, styles, texts.
- `dev/art3d/` the six mercs as 3D models (Python with Blender's `bpy`). `get.sh` once, then `make.sh NAME`: renders 148 to 232 small pictures per merc into `fr/`, `loose.py` proves nothing floats next to a body (he found a floating hand once: never again), `red.py` makes the red team out of the blue pictures, `pack.py` packs `img/m0..m11` (merc * 2 + team), `h0..h5` (big, for the menu), `heads` (portraits) and `dev/art/atlas.json`. Who is who: `six.py` (clothes, weapons, hair of five), `samo2.py` (Samodiva), `pose.py` (how they stand, run and hold), `frames.py` (which pictures). **He approved every one of the six by eye: don't change their looks unless he asks.** Free base figures, see `LICENSES.txt`; keep that file.
- `dev/art/` C programs that draw the arena (`arena.c`, `bg.c`, `barrel.c`), `bake.py` packs them into `img/`. `sh dev/art/make.sh` (its first lines say how). `graf.raw.gz` is the graffiti on the walls, one grey byte per pixel, 3660 x 1100. **If you move a platform in `rules.js` (`R`), move it in `arena.c` too**, or the picture and the ground no longer match.
- `icon*.png`, `app.webmanifest`, `card.jpg` the home screen icon (Kuker's mask), the Android install info and the picture shown with the link. Made by `dev/art3d/icon.py` and `brand.py`. `build.py` adds a tag from their contents (`{{PIC}}`) to shared links, because chats remember one picture per address.
- `dev/sound/` `effects.py` and `music.py` make all sound. `offsets.json` says where each effect sits in `snd/fx.mp3`.

## Numbers worth knowing
- Distances in px of the world: 3660 wide, floors 120 apart. Run 222 px/s, jump 616 px/s up (148 px high), gravity 1283, faster fall after a jump, floaty after the second one. Dash 180 px.
- Health 625 (sniper) to 1688 (flamethrower). Full arrow 250, full sniper shot 375, shotgun blast 213, minigun 13 a bullet at 20 a second.
- Deathmatch 20 kills or 4 minutes (both his choice; whoever leads when the clock runs out wins). Level at 0:00: the next kill (or point) wins, so there are no draws. The last minute is called out, the last ten seconds are counted (`clock` in `game.js`). He wants urgency, not a longer match. King of the hill 100 points or 5 minutes, with a call at 10 points left. Respawn 8 s, 3 s protected. The MVP (`mvp` in `game.js`) is the best player of the match even if his team lost: the most points for work done (`PTS`, `earn`, `blame` in `rules.js`), not for the last bullet, compared with what his merc usually makes (`PAR`). The host counts, the points travel in the snapshot. Changed a merc's strength or added one? Measure `PAR` again with `node mvp.js 200 tdm par`, and `koth`. MVPs are counted next to the wins, per merc or per friend (`tally`). It does not turn a loss into a win.
- A sentry lasts 30 s. Orb powers cost 30 or 35. A kill drops 3 orbs or more.
- Shots pass the thin platforms, only solid ground stops them.

## Online play, the parts that are easy to break
- One phone runs the match (host). It sends a snapshot about 30 times a second plus numbered notes for events (`note` on the host, `hear` on the guest). Each phone moves its own merc. Only the host counts damage.
- A new ability needs: the rule in `rules.js`, a drawing, a sound, an icon, and, if it creates something the guest can't see by himself, a note. Shot types (`t` 1 to 12) go through note `s`, clouds and auras (`FLD`) through note `f`.
- If the host drops out, `takeOver` lets the guest carry on and the host can come back into his seat.
- A state must stay under 4 KB. Everything heard from the other phone is untrusted: clamp it.

## Tests
In `dev/test`, fast, need only node:
- `node abilities.js` fires every ability, sentry, power and perk once and prints what it did
- `node loadouts.js` and `node matches.js` 2,160 loadouts and bot matches, must say problems 0
- `node balance.js 60 .5` why each merc wins or loses. Healthy: everyone about 43 to 57 %
- `node fairness.js 50 .2 1 tdm` a weak player on Normal should win 50 to 65 % (`0` Easy, `2` Hard, `koth` for the hill)
- `node arenabalance.js 100 2` who is strong in which arena (wins only counted when the other team does not have the same merc). Give it 150 matches or more
- `node air.js 20 2` and `node hop.js 14 2` how much the bots jump, and whether they hop on one spot
- `node walk.js` can a player walk through every arena, no gap too low (problems 0). Run it after moving anything
- `node stuck.js 20 2` where bots get stuck (0.1 % of the time or less), with the places
- `node giveup.js` hurt bots must not stand around in plain sight (he noticed it)
- `node mvp.js 120 tdm` (or `koth`) does the MVP go to the one who played best, `node cheat.js` tricks that must not pay
- `node annoy.js 20` spawn deaths, pile-ups, failed retreats
- `node clock.js` the end of a match: the leader wins, level goes on until somebody scores
- `node noaim.js` proves nothing bends the aim

In `dev/test/phone`, a real browser (python playwright, Chrome; for `link.py` run `npm install` in `dev/test` once):
- `python3 link.py rtc`, `relay`, `one`, and `python3 link.py rtc away` two phones by link, drop-outs, switching apps
- `python3 ../../art3d/loose.py` (needs the `fr` folder) looks for loose pieces in the mercs' pictures
- `python3 feel.py` does it still move like the version he loved (how to run it: first lines)
- `python3 smooth.py` even movement at 60, 90 and 120 Hz, must say problems 0
- `python3 look.py` pictures of the menu and every ability. Look at them.
- `python3 ending.py` the last minute, the countdown and a level ending, alone and on two phones
- `python3 mvp.py` the MVP on the result screen, when you lose too, and the same one on two phones
- `python3 cancel.py` calling off a special: every ability, on three screen sizes
- `python3 controls.py` dying while tapping, a held arrow, an early special, calling off a shot, leaving, alone and online
- `python3 fuzz.py` random presses, `python3 full.py 0` a whole match

For balance changes run `balance.js` more than once: 20 matches are noise.

## Not done yet, in the order the owner knows
More arenas, levels and ranks, a solo campaign that gets harder but stays fair, more mercs. Known weak spot: Samodiva on king of the hill (a weak player wins about a third).
Never confirmed on real phones: lag between two phones, frame rate on older phones, how the sounds feel.
