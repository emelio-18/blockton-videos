# Old Blockton studio: how to make and schedule one episode

Each scheduled run makes ONE new episode of the "In this village…" series and schedules it on
YouTube + TikTok (through Buffer) for the time slot named in the run's instructions.
The owner is Stan (Jamaica). He is not watching: never stop to ask him anything; decide, and say what you decided.

## Hard rules (from Stan)
- Blender + code only. Never Higgsfield or any AI video generator.
- "Perfect rendering": check the work (stills at full size, speech check, final-file checks) before it goes out.
- Not made for kids, and no 18+ restriction. Public.
- 720x1280, 30 fps, 20-25 s (shorter = more people watch to the end and rewatch; this is what YouTube rewards).
- New story every time: read `studio/episodes.json` and never repeat a premise.
- After posting, give a title + description for TikTok, YouTube Shorts and Instagram (Instagram is posted by Stan by hand).

## 0. Setup (≈1 min)
```
cd <repo>/studio && bash setup.sh        # ends with SETUP-DONE; work folder is /home/claude/work
```
The repo is github.com/emelio-18/blockton-videos (public). If it is not already on disk, `git clone` it.
Everything below runs in `/home/claude/work`. `ref/` holds two earlier full episodes (ep3, ep4) to borrow from
(paths inside them say /home/claude/ep3 or ep4; change to /home/claude/work if you copy code).

## 1. Story + narration (≈20 min)
Format that works (measured: "10 Words A Day" got 1,255 YouTube views, 18 s average TikTok watch):
- Line 1 is the hook: "In this village, <one strange rule with a NUMBER>." The number is shown floating above heads all episode.
- COLD OPEN (required, Dec 2026 stats: almost every video stalls at ~1,200 views = people swipe in the first second):
  the first frame and the whole of line 1 show the CRAZIEST moment of the episode (a flash-forward of the climax:
  Grandma flying, the hat tower falling, coins exploding…), mid-action, big and centred, with a sound hit at t=0.
  No calm establishing shot, no slow camera move at the start. At the end of line 1, hard cut back to the start of the story.
  How: make a shot at time 0 that calls the climax shot's function with a shifted time (e.g. `def X0(t): CLIMAX(t+offset)`)
  and choose the offset so frame 0 is already the peak of the action. Start narration at ~0.05 s, no lead-in silence.
- What has worked best: "The Tallest Person Is King" got ~3x the normal views. Prefer premises with a COMPETITION,
  CHEATING, and EVERYONE FIGHTING OVER ONE PRIZE (a title, a crown, the last of something), with a visible score/number.
- Escalate with 2-3 villagers bending the rule (Uncle, Grandma, the narrator "I" = hero, girl, v1, v2, grandpa).
- Grandma usually wins in a surprising way. The white duck (red scarf) is always the final twist,
  and speaks ONE short line in a deep voice (id `D1`, e.g. "Too tall.", "Bless you.", "Your turn.").
- ENDING (from Stan's YouTube retention graphs, Dec 2026): on every video the audience falls off a cliff in the last 2-3 s,
  exactly when the spoken "Comment A if… B if…" line and the A/B card scene play. People who stay that long would otherwise
  loop and rewatch (his best videos average 94-102% of their length watched, so loops are what push them).
  So: NO spoken comment line and NO separate A/B card scene. The duck's line (`D1`) is the LAST thing, then a hard cut back
  to frame 0 within 0.3 s (no fade, no hold, no music tail). Show the A/B question only as on-screen text/cards that pop in
  DURING the duck's line (template caps.py already does this: set `CTA=(a,b)` at its top); the question also goes in the post text and the
  pinned comment. Best: make the duck's line or the last narration flow straight into the hook so the loop is seamless.
- Delete the `L15` line from voice.py's list; keep the phoneme fix code harmless. Keep ~10-12 lines, 8-10 words max per line, total 20-25 s (≈600-750 frames; shorter render too).
- Plain English, short words. The narrator voice is a Mandarin voice reading normal English (slight accent). Do not write broken English.

### Open and close loops (Stan's rule: every script is written this way)
Every line must ANSWER the question the last line left in the viewer's head AND open a NEW one ("wait, what?").
The viewer can never reach a point where nothing is unanswered, so they can't scroll away. Close the last loop only in the
duck's line, which is the very end of the video (see ENDING above).
How to write it: next to each line, write the question it leaves open. If a line leaves no question (just description),
cut it or rewrite it. Use turns: "But…", "Then…", "So…", "Until…", "Only one…". Hold back the WHY: show the effect first,
explain one line later. Keep a visible open loop on screen the whole time (the number above heads, an object everyone wants).
Example (the sneeze episode, annotated):
  "Every sneeze costs 100 coins."        -> who pays? what happens?
  "So nobody sneezes. Ever."             -> ever? how?
  "Grandma hasn't sneezed in 40 years."  -> what does that make her?
  "So she's the richest one in the village." -> what could go wrong?
  "Then a duck walked in. A very fluffy duck." -> uh oh… who will sneeze?
  "I held it. Uncle held it. But Grandma…" -> (sneeze) -> where do 40 years of coins go?
  "…they all landed on the duck."        -> so who's rich now? how does Grandma feel?
  "And Grandma? She feels amazing." / duck: "Bless you." -> closes it; hard cut back to the start.
Avoid a line that closes everything mid-video (e.g. explaining the whole twist early). The twist answer comes in the last 6 s.
Fresh premise seeds (prefer competition/cheating/one prize; use one, or invent; check episodes.json): whoever has the biggest dumpling is mayor / the last person awake owns the village for a day / the best kite flyer gets the golden roof / the person with the most friends gets the only umbrella / everyone gets one wish per year / laughing makes you float /
your shadow does your chores / the loudest person sleeps outside / rain only falls on liars / you age backwards on your birthday /
whoever finds the golden egg rules for a day / every lie makes your hat taller / dumplings grant one hour of flying /
every step costs a coin / the moon visits the best cook / winter lasts until someone laughs.

Edit the `L=[...]` list in `voice.py` (id, text, pause after), run `python3 voice.py`.
It tries several voice blends/speeds and keeps the take the speech checker hears exactly ("match 1.00").
If a line keeps mis-hearing, reword it (e.g. "nine hats" -> "ten hats"). `L15` gets a phoneme fix so "A" is said as the letter.
Output: `vo.wav` + `tl.json` (word timings; scenes are timed with `S('L5',3)` = start of word 3 of L5, `E('L5')` = end).

## 2. Scenes (≈45 min)
`ep.py` (currently the snowball episode) is the template. Keep everything above `# ---- coins`-style episode props and
the `SH.sort(...)` tail; replace props and `@shot(...)` functions.
Kit API (kit.py):
- `Char(who,jacket,pants,clasp,scale,hair)`; who = hero/girl/uncle/grandma/grandpa/v1/v2. Cast already built in ep.py.
- `c.pose(x,y,z,ry,lean,side,aL=(fwd,side,inward),aR=…,lL,lR,head=(nod,turn,tilt),sq,crouch,pitch, pin='R',pk=1)`
  Signs: +lean / +pitch tip FORWARD; +head[0] nods DOWN (negative = look up); ry=0 faces camera.
  `pinch(t)` = hand on nose pose. `c.expr(face)`: smile blink happy talk sad flat shock scream mute angry shout brave
  (+ hero 'sly', uncle 'proud'/'shy').
- `Duck()`: `duck.pose(x,y,ry,z,nod,turn,open_,bob,sc)`, `duck.w[0/1]` wings, `duck.neck`, `duck.top()`.
- Numbers above heads: `num(c,value,scale,dz,col=None)` or `c.num.set(text,pos,cam,scale,col)`; red '#ff4a2a' for zero/loss.
- `Tower(V,3,flag).set(floors,pos,ry=…)` = background houses; `town((1,2,1,2))` sets the 4 towers.
- `st.look(pos,target,lens)`, `st.fill(pos,target,energy,size,col)`; light modes 'day','dusk','morning','night'.
- `burst(t,t0,center,r,h,size,n,dur)` = snow puffs; helpers sm/mix/vm/pop/pulse/wob/shake/add; `cards['A'/'B']` signs.
- Vertical frame: visible width ≈ distance×13.5/lens, height ≈ distance×24/lens. Keep numbers and faces inside.
- `@shot(name,start,light,[visible things],snow)`. Things not listed are hidden. Change visibility only at cuts.
Checking (do all of these, fix, repeat):
1. `SPP=4 W=270 python3 ep.py stills s1 <times…>` then `python3 sheet.py s1.jpg 7 "s1/*.png"` and LOOK at the sheet.
2. `python3 ep.py prev` (every 3rd frame, low res) -> contact sheets of `prev/*.jpg` for motion problems.
3. `SPP=5 W=720 python3 ep.py stills f1 <10-14 key times>` and look at them full size.
Pacing (retention dipped between 3 s and 12 s on the slower videos): something must visibly change every 2-3 s
(a new cheat, the number jumping, a cut, a character reacting). No line that only sets the scene with nothing moving.
Things that went wrong before: numbers cut off at frame edge or covering faces, arms through heads, hair through hats,
roof tips floating, objects passing through bodies, props popping in mid-shot, snow puffs over faces, captions over faces,
duck too close to camera (fills frame), feathers/coins too big. Shorts are watched small: make the main action big and centred.

## 3. Render (≈1 h 50 min for ~1000 frames at ~7 s/frame)
`(SPP=5 nohup setsid python3 ep.py video 0 99999 > render.log 2>&1 &)` then call `bash waitr.sh` over and over
(each call waits ~9 min, restarts the render if it died, prints progress). It resumes from saved frames.
Stay in the turn while it renders (a background program is stopped soon after your reply ends). Do sound and captions meanwhile
(run them with `nice -n 10` so the render keeps speed). Look at a contact sheet of finished frames once or twice.

## 4. Sound + captions (during the render)
- `audio.py`: synth helpers at top (pluck, flute, pad, drum, wood, gong, whoosh, popn, bell, quack, splat, crunch, laugh,
  jingle, choo (sneeze), gasp, creak, stomp…); write the episode's music (`daysec(...)`) and effects under `# ---- music`/`# ---- effects`.
  Effects must NOT sit on top of key words. `python3 audio.py && bash master.sh` -> −14 LUFS `mixn.wav` + what the speech
  checker hears per line. If a word mis-hears in the mix but not in `vo.wav`, lower nearby music/effects or lift the word
  (see the `for i_,w_,g_ in(...)` boost loop in ref/ep4_audio.py).
- `caps.py`: set `KEY` (highlighted words) and `Y` (caption height per line; default 905, use ~1090-1150 when a face is mid-frame,
  155 for the CTA). `python3 caps.py`. Extra on-screen sound words: see ref/ep4_caps_with_sfx_words.py.

## 5. Export + final checks
`bash export.sh village-<slug>` -> prints missing frames (must be []), black/freeze lines (must be none), −14 LUFS,
what a listener hears (must match the script), and makes `final.jpg` (27 frames). LOOK at final.jpg (captions on faces? overlaps?).
If something is wrong and fixable, fix and re-render only the affected frames (delete those PNGs, run the render again).

## 6. Post (Buffer)
1. `cp village-<slug>.mp4 <repo>/ && cd <repo> && git pull --rebase && git add … studio/episodes.json && git commit && git push origin main`
   (add the episode to `studio/episodes.json` in the same commit). Commit messages end with the attribution lines from the session.
   Check `curl -sL https://raw.githubusercontent.com/emelio-18/blockton-videos/main/<file> | sha256sum` equals the local file.
2. Buffer org "My organization" `6b1744f496e194e446833873`. YouTube "Old Blockton" `6b1745805ead0a865d4ea149`,
   TikTok "blockton3" `6b1745c05ead0a865d4ea752`. Timezone America/Jamaica (UTC−05:00). Slots 07:30, 13:00, 20:00 daily.
3. If the target slot is still ≥3 min away: `create_post` on both channels with `schedulingType: automatic`,
   `mode: customScheduled`, `dueAt: <YYYY-MM-DD>T<HH:MM>:00-05:00` (the run's slot).
   If the slot has passed: `mode: shareNow` and tell Stan it went out late.
   `assets: [{"video":{"url":"https://raw.githubusercontent.com/emelio-18/blockton-videos/main/<file>"}}]`
   YouTube metadata: `{"youtube":{"type":"short","title":…,"categoryId":"24","madeForKids":false,"privacy":"public","notifySubscribers":true}}`.
   TikTok: no metadata needed. (`upload_asset` does not work with this connector; the url form does.)
4. YouTube allows ~3 posts per rolling 24 h through Buffer. If a post comes back with "daily posting limit", use `edit_post`
   with `mode: customScheduled` and a `dueAt` just after the 3rd-most-recent YouTube post turns 24 h old.
   Buffer also refuses at create time with "maximum number of posts YouTube allows in a day (2)": it counts posts per
   calendar day (America/Jamaica). Then put the YouTube post on the next day that has fewer than 2, at a time between
   the slots (e.g. 10:15 or 16:30) so it does not land on top of another episode; keep TikTok at the slot time
   unless another episode already sits there (then use a time between slots). Check `list_posts` first.
   Seen 13 Dec 2026: Buffer ACCEPTED a 3rd YouTube post for the day at create time, but the posts that failed at send
   time with "daily posting limit" (12 Dec 13:00, 13 Dec 10:15) each had 2 YouTube posts SENT in the 24 h before them;
   every post that went through had at most 1. So treat the YouTube limit as 2 SENT posts per rolling 24 h: before
   scheduling, count YouTube posts with status sent (or scheduled earlier) in the 24 h before your time, and if there
   are already 2, move the post to a few minutes after the older one turns 24 h old. Also look for YouTube posts with
   status error and tell Stan (they need to be rescheduled by hand or by a later run).
   Seen 15 Dec 2026: Buffer now refuses at create time with "maximum number of posts YouTube allows in a day (1)".
   So plan for ONE YouTube post per calendar day (America/Jamaica) and >24 h after the previous one; the YouTube queue
   is days behind TikTok, so list_posts first and take the first free day (e.g. 16:30). Tell Stan the YouTube date.
   Seen 22 Dec 2026: Buffer's plan allows only 10 SCHEDULED posts per channel ("Scheduled posts limit reached. 10 of 10").
   The YouTube queue sits at 10, so create the TikTok post first; if YouTube is refused, wait (in the turn) until the next
   scheduled YouTube post sends (list_posts shows its dueAt; it frees a spot within ~1 min) and create it then.
   Seen 23 Dec 2026: when that next send is hours away, a draft still works: `create_post` with `saveToDraft: true`
   (full YouTube metadata) is accepted at 10/10. Tell Stan the draft is ready and the date to schedule it for.
   Seen 23 Dec 2026 (evening): the 10-post cap counts scheduled posts across ALL channels of the org, not per channel:
   after a YouTube post sent (9 YouTube + 1 TikTok scheduled) YouTube was still refused at "10 of 10". So once the
   TikTok post is created, expect the YouTube one to need the draft fallback unless the total is below 10.
   Seen 24 Dec 2026 (twice): with 10 YouTube posts scheduled, a TikTok customScheduled post was still ACCEPTED, and only
   YouTube was refused at "10 of 10". So the cap looks per channel after all; still create TikTok first, then YouTube (draft if refused).
5. Confirm with `get_post` (status scheduled, or sent + externalLink if shareNow).
Text style: YouTube text ends `#shorts #inthisvillage #storytime #animation #roblox`; TikTok text uses CAPS on key words,
emojis, "Comment A … or B … 👇" and ends `#inthisvillage #storytime #roblox #animation #fyp`.

## 7. Report to Stan (SendUserMessage)
Also give him ONE pinned-comment question to paste and pin on YouTube and TikTok (Buffer cannot pin comments), e.g. "Which one would you be: Grandma or Uncle? 👇", and remind him to reply to comments in the first hour after it posts.
Short: episode title, when it will post (or links if live), the three titles+descriptions (TikTok, YouTube Shorts, Instagram
Reels caption), and any problem. Send the mp4 with SendUserFile for Instagram.

## Time budget and fallbacks
Run starts ~4 h 40 min before the slot. If the render has not started 2 h 15 min before the slot, simplify (fewer/shorter shots,
keep ≤ 900 frames). Never post a video that failed the checks: if it cannot be fixed in time, post it late rather than broken,
and say so. If setup, Buffer or git fails, report exactly what failed to Stan.
