# Old Blockton studio: how to make and schedule one episode

Each scheduled run makes ONE new episode of the "In this village…" series and schedules it on
YouTube + TikTok (through Buffer) for the time slot named in the run's instructions.
The owner is Stan (Jamaica). He is not watching: never stop to ask him anything; decide, and say what you decided.

## Hard rules (from Stan)
- Blender + code only. Never Higgsfield or any AI video generator.
- "Perfect rendering": check the work (stills at full size, speech check, final-file checks) before it goes out.
- Not made for kids, and no 18+ restriction. Public.
- 720x1280, 30 fps, 45-60 s (dramatic story style, see section 1).
- New story every time: read `studio/episodes.json` and never repeat a premise.
- After posting, give a title + description for TikTok, YouTube Shorts and Instagram (Instagram is posted by Stan by hand).

## 0. Setup (≈1 min)
```
cd <repo>/studio && bash setup.sh        # ends with SETUP-DONE; work folder is /home/claude/work
```
The repo is github.com/emelio-18/blockton-videos (public). If it is not already on disk, `git clone` it.
Everything below runs in `/home/claude/work`. `ref/` holds two earlier full episodes (ep3, ep4) to borrow from
(paths inside them say /home/claude/ep3 or ep4; change to /home/claude/work if you copy code).

## 1. Story + narration (≈30 min)
STORY STYLE (Stan, 28 Dec 2026): dramatic, emotional mini-epics, like a Roblox story-animation he sent
(a boy who carries dinner every night to a masked prisoner in 1,000 chains, under a one-armed demon king who hasn't
stood in 10 years; the prisoner turns out to be his mother, who sat in chains for 10 years to protect him, and the
demon's missing arm is hidden inside the boy's wrapped arm; it ends "He has one arm. I have the other.").
Keep the blocky Chinese-village world and cast, but tell stories in that style:
- First person. The narrator ("I", the hero) has a name and a visible MYSTERY on his body or life
  (a wrapped arm, a mask, a locked box, a scar, a job nobody else will do).
- Line 1 drops you into a world with a dark/strange fact and a hook: e.g. "The dragon won, and every night I carry rice
  to the one thing it fears." (it may start "In this village…", but it does not have to). Show a number on screen when it helps
  (years, chains, soldiers), as an open loop.
- Plant 2-3 mysteries in the first 15 s (who is the prisoner? why hasn't the king moved? what's under my wrap?).
- A THREAT arrives ("But tonight, the butcher followed me down."), the hero is in real danger.
- REVEAL that turns everything around and answers the planted mysteries one by one, each answer opening the next
  question (the protector was his mother; the "monster" was guarding him; the missing thing was on him all along).
- CLIMAX: the biggest image of the episode (a giant falls, 10,000 soldiers turn, chains break), then a short, quiet,
  emotional exchange (1-2 lines of dialogue, a second voice is fine).
- ENDING: a short callback line that ties the first mystery to the last image ("Ten years, she sat down for me.
  So tonight, I stood up for her."). That line is the LAST thing (see ENDING below).
- Serious, not jokey. No duck gag is required (the duck can appear as a side character or not at all).
- Villains/creatures: build them blocky with kit helpers (box/addbox/addsph): giants, a stone general, a dragon, masked
  guards, chains (rings of boxes), cages, a throne. Big scale contrast (tiny hero vs huge villain) reads well on a phone.
  Use 'night'/'dusk' light, embers/snow `burst`, low camera angles for the giant, slow push-ins for reveals.
- Music: tense pads, low drums, a gong at the reveal; let the climax hit hard, the final line sit almost silent.
- Length: 45-60 s (≈1,350-1,800 frames), ~16-24 short lines. Every 2-4 s a new image or cut.
- COLD OPEN (still required): frame 0 + line 1 show the most striking image (the chained prisoner, the giant above),
  big and centred, with a sound hit at t=0; no slow establishing shot. Start narration at ~0.05 s.
- ENDING (from Stan's retention graphs): audiences leave in the last 2-3 s if anything trails after the story.
  NO spoken "Comment A…" line, no card scene. The callback line is the last thing, then a hard cut back to frame 0
  within 0.3 s. Show an A/B question as on-screen text during the last line only (caps.py `CTA=(a,b)`, e.g.
  "A = she should leave  B = she should stay"); it also goes in the post text and pinned comment.
- In voice.py, a second speaker can use the `D1` branch pattern (pick a fitting voice); delete the `L15` line.
- Plain English, short words. The narrator voice is a Mandarin voice reading normal English (slight accent). Do not write broken English.

### Open and close loops (Stan's rule: every script is written this way)
Every line must ANSWER the question the last line left in the viewer's head AND open a NEW one ("wait, what?").
The viewer can never reach a point where nothing is unanswered, so they can't scroll away. Close the last loop only in the
final callback line, which is the very end of the video (see ENDING above).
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
Story seeds in the new style (use one or invent; check episodes.json):
the girl who feeds the stone giant that guards the village gate, and why it has never opened its eyes /
I sweep the temple of the sleeping dragon; it only wakes for one name, and it's mine /
the masked general who lost every battle on purpose to keep one prisoner alive /
grandma has guarded the well for 60 years; tonight something climbed out /
the village lantern must never go out; I'm the boy who lights it, and I've never seen my father /
the emperor's empty throne, and the old servant who still bows to it every morning.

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

Audio tips (29 Dec 2026): if a line passes in `vo.wav`/`c2.wav` but mis-hears in `mixn.wav`, the limiter is crushing a loud
onset: LOWER that word in the boost loop (gain .75-.8) instead of lifting it. If voice.py's pause pinning squeezes words
(a line with commas and a period), fix that line's word times in tl.json from the real silences before scenes/captions.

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
   Seen 29 Dec 2026: YouTube create_post (customScheduled) was refused with "Automatic publishing to YouTube is not available
   on the Free plan right now". TikTok still scheduled fine. Fallback used: `saveToDraft: true` with full YouTube metadata
   (accepted); tell Stan the draft needs scheduling by hand (or a plan upgrade).
5. Confirm with `get_post` (status scheduled, or sent + externalLink if shareNow).
Text style: YouTube text ends `#shorts #inthisvillage #storytime #animation #roblox`; TikTok text uses CAPS on key words,
emojis, "Comment A … or B … 👇" and ends `#inthisvillage #storytime #roblox #animation #fyp`.

## 7. Report to Stan (SendUserMessage)
Also give him ONE pinned-comment question to paste and pin on YouTube and TikTok (Buffer cannot pin comments), e.g. "Which one would you be: Grandma or Uncle? 👇", and remind him to reply to comments in the first hour after it posts.
Short: episode title, when it will post (or links if live), the three titles+descriptions (TikTok, YouTube Shorts, Instagram
Reels caption), and any problem. Send the mp4 with SendUserFile for Instagram.

## Time budget and fallbacks
Run starts ~6 h 40 min before the slot (render of 1,500-1,800 frames ≈ 3-3.5 h). If the render has not started 4 h before the slot,
cut it to ≤ 1,350 frames (45 s) by tightening shots. Never post a video that failed the checks: if it cannot be fixed in time, post it late rather than broken,
and say so. If setup, Buffer or git fails, report exactly what failed to Stan.
