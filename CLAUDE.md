# Dream Mayhem: read this first

A 2D arena shooter for phones, played sideways in the browser. Live at https://venislavchbusiness-vcpwrt.github.io/dream-mayhem/
One page, no framework, no server. The owner is not a programmer: talk to him in plain words, keep replies short enough for a phone, and say honestly what was tested and what wasn't.

## The loop
1. Change files in `dev/`. **Never edit `index.html` in the root by hand**: it is built from `dev/src`.
2. `python3 dev/build.py`
3. Test (below).
4. `sh dev/publish.sh "what changed"` saves to `main` and updates the live page (branch `gh-pages`). It shows up within about 10 minutes. Everybody has to close the game fully and open it again. Players on different versions should not play together.

If a push is refused, the Claude GitHub App has no access to this project: github.com/apps/claude/installations/select_target, pick the account, add dream-mayhem, Save.
Work on a branch or test locally first when a change is big. `gh-pages` holds only the game, nothing from `dev/`.

## What the owner wants (keep to this)
- **The feel is right. Don't touch run speed, jumps, gravity, dash or the guns' numbers** unless he asks. He said it "feels exactly like I remember".
- Not chaotic, not too fast. Challenging but manageable. Slow, long strides, no fast little legs.
- **No auto-aim.** The shot goes where the thumb points.
- Big buttons with clear gaps. A press on jump must never shoot. Jump and shoot are on the right, arrows on the left.
- An aimed special (hook, rocket and so on), and the bow, rifle and shotgun, can be called off: thumb back inside the button's circle, let go (`backOut` in `game.js`). No cross or text for it, he does not want that. A plain tap still fires straight ahead.
- All mercs heal once they stop fighting for 3 seconds.
- The mercs are even with each other, but each is strong in his own area.
- Everything unlocked, no paying to win. Fight noises are fine. The painted red barrels are only decoration, and that is fine.
- Deathmatch is the main mode, then king of the hill.
- Our own look, names, sounds, music and arena. The rules are modelled on a discontinued arena shooter he used to play. Never add that game's art, sounds, names, maps or code.
- The mercs are Borsuk, Yastreb, Kuker, Panela, Iskra, Samodiva. Never name one Veni or Icko.

## Where things are
- `dev/src/rules.js` the game itself, 60 steps a second, no drawing: mercs (`CLS`), perks (`PERK`), abilities (`ABIL`), sentries (`SENT`, `SHPS`), orb powers (`POW`), arena (`R`, `PICK`), damage, bots (`bot`, `BE` how well each merc is played, `SK` skill per difficulty), `tick`. Runs in node, so tests are fast.
- `dev/src/game.js` everything you see and touch: `frame` draws, `events` turns rule events into sounds and effects, `arc` is the aim preview, `hud`, `pads` and `slots` are the buttons, `readInput` the thumbs, `netInit` to `guestSend` online play, `netUI` the "Play together" screen, `sharp` lowers sharpness on slow phones, `loop` runs it all.
- `dev/src/art.js` the mercs' skeleton animation (`anim`, `drawMerc`) and all icons (`icon0`).
- `dev/src/link.js` connects phones by a link. It gives the game a "room": `presence` (your state, sent whole), `onPeers`, `join`. First straight from phone to phone (WebRTC). Backup: two free public MQTT relays, encrypted with a key made from the code in the link. Those are test services without guarantees, fine for a few friends only.
- `dev/src/page.html` menu, styles, texts.
- `dev/art/` C programs that draw the pictures (`arena.c`, `mercs.c`, `bg.c`, `barrel.c`), `bake.py` packs them into `img/`. `sh dev/art/make.sh` (its first lines say how). `graf.raw.gz` is the graffiti on the walls, one grey byte per pixel, 3660 x 1100. **If you move a platform in `rules.js` (`R`), move it in `arena.c` too**, or the picture and the ground no longer match.
- `dev/sound/` `effects.py` and `music.py` make all sound. `offsets.json` says where each effect sits in `snd/fx.mp3`.

## Numbers worth knowing
- Distances in px of the world: 3660 wide, floors 120 apart. Run 222 px/s, jump 616 px/s up (148 px high), gravity 1283, faster fall after a jump, floaty after the second one. Dash 180 px.
- Health 625 (sniper) to 1688 (flamethrower). Full arrow 250, full sniper shot 375, shotgun blast 213, minigun 13 a bullet at 20 a second.
- Deathmatch 20 kills or 4 minutes (both his choice; whoever leads when the clock runs out wins). Level at 0:00: the next kill (or point) wins, so there are no draws. The last minute is called out, the last ten seconds are counted (`clock` in `game.js`). He wants urgency, not a longer match. King of the hill 100 points or 5 minutes. Respawn 8 s, 3 s protected.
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
- `node annoy.js 20` spawn deaths, pile-ups, failed retreats
- `node clock.js` the end of a match: the leader wins, level goes on until somebody scores
- `node noaim.js` proves nothing bends the aim

In `dev/test/phone`, a real browser (python playwright, Chrome; for `link.py` run `npm install` in `dev/test` once):
- `python3 link.py rtc`, `relay`, `one`, and `python3 link.py rtc away` two phones by link, drop-outs, switching apps
- `python3 look.py` pictures of the menu and every ability. Look at them.
- `python3 ending.py` the last minute, the countdown and a level ending, alone and on two phones
- `python3 cancel.py` calling off a special: every ability, on three screen sizes
- `python3 controls.py` dying while tapping, a held arrow, an early special, calling off a shot, leaving, alone and online
- `python3 fuzz.py` random presses, `python3 full.py 0` a whole match

For balance changes run `balance.js` more than once: 20 matches are noise.

## Not done yet, in the order the owner knows
More arenas, levels and ranks, a solo campaign that gets harder but stays fair, more mercs. Known weak spot: Samodiva on king of the hill (a weak player wins about a third).
Never confirmed on real phones: lag between two phones, frame rate on older phones, how the sounds feel.
