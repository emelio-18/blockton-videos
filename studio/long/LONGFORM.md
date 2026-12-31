# Old Blockton long-form episodes (15+ min), Mon/Wed/Fri/Sun 8 PM Jamaica

Stan's rules: Blender + code only (no Higgsfield). Check everything before posting. Not made for kids, not 18+, public.
Post automatically, without asking. Then message Stan the titles and descriptions for YouTube, TikTok and Instagram,
a pinned-comment question, and the thumbnail (Buffer can't set YouTube thumbnails, he sets it in YouTube Studio).

## Format (copied 1:1 from the reference video Stan sent)
First-person kid narrator, dark fantasy, Roblox-style blocky world, night palette (purple sky, orange torches).
- Cold open (~20 s): the climax image first ("Tonight, ten thousand demons turned around...") and why, then "let me go back to the beginning".
- A ritual the kid does every night, a mystery object on the kid (bell, wrap, glove...), a chained / hidden giant, a ruler who hasn't
  moved in years, a cruel captain who follows the kid.
- Plant 3+ mysteries early and pay every one off (Ep1: the bell's heartbeat, rice pushed back, scratches on the wall, Grandma's last step).
- Re-hook every ~2 min with a short punchy line ("But the beast isn't the scariest thing in Ashfall.").
- Climax: the object is taken, the chains break, the prisoner is family, one hit, the ruler stands, the army turns.
- End on a short callback line that mirrors the cold open, hard cut ("He has ten thousand demons. / I have his heart.").
- Captions: 2-3 words, all caps, yellow for key words/names/numbers.
- 230-260 lines, ~2,900 words, one shot per line -> about 16-17 minutes. Lines 6-16 words. Gaps .4-1.0 s (longer = drama).
- Every episode is a NEW standalone story with a new kid, new object, new place (different set mix and palette accents). Never reuse
  Ep1's plot beats word for word. Log every episode in long/episodes_long.json (title, object, twist).

## Files
- `long/ep01_src.py` the full example: cast, voices, lines + one shot per line, music moods. Copy it to `long/epNN_src.py` and write the new story.
- `long/engine.py` renders shots. Sets: pit, throne, village, forest, cliff, cell, battle. Poses: stand idle walk run carry kneel sit chained
  point raise shield fight punch fall lie facedown lifted hug sad lookup bow cower reach throw armsout (+ `p` overrides).
  Cast extras: bell, mask, helmhorns, demonface, horns, crown, armor, cape, robe, cuffs, wrapL/wrapR, onearm, aura; hairstyle short/long/spiky/bun/bald.
  Props: tray bowl sword lantern box key scroll rock egg orb mask_item cage chainweb army embers fire throne bellitem hook tally.
  Camera: `on` + shot wide/med/close/xclose/low/high/top (+az/dist/h/dz/lens) or explicit pos/look. `held_by` puts a char in another's hand.
  `anim` = {"dur": 2.5, "shake": .8, "to": {"cast": {...}, "props": [...], "cam": {...}}} for 5-7 big moments only.
- `long/voice_long.py` voice + word timings (cached per line in WORK/takes, only changed lines are redone). Narrator speed .92.
- `long/sound.py` music by mood sections + keyword sound effects + ducking -> mixn.wav at -14 LUFS.
- `long/assemble.py full|teaser|frame` -> full.mp4 (1280x720, must be < 95 MB) and teaser.mp4 (720x1280, ~58 s, end card).
- `long/checkpv.py WORK/preview` flags black / flat / blown-out previews.

## Steps (start ~6.5 h before 8 PM; the whole run takes ~4-5 h)
1. `bash studio/setup.sh` (also installs opencv-python-headless), `export WORK=/home/claude/work`.
2. Write `long/epNN_src.py` (new story), run it -> WORK/story.json. Check: >= 2,800 words.
3. Start `python3 long/voice_long.py` in the background (~60-90 min).
4. `SPP=3 python3 long/engine.py preview`, then `python3 long/checkpv.py $WORK/preview`, then LOOK at contact sheets of all
   previews (montage 8x8). Fix every black, blocked, empty or confusing shot in the src (camera az/dist, positions) and re-preview
   the fixed ones (`engine.py preview s012 s047 ...`). Common fixes: for stair shots use az=faz(k, off); giants need explicit pos/look;
   cameras inside the village houses -> smaller dist.
5. `SPP=10 python3 long/engine.py stills` (~20 s each). After voice is done: `SPP=5 python3 long/engine.py anim`.
6. Check the voice: total >= 15:30 (add lines if short), LOW MATCH list must be empty (rewrite those lines).
7. `python3 long/sound.py`, `python3 long/assemble.py full`, `python3 long/assemble.py teaser`.
8. Check: duration >= 15:00, size < 95 MB, contact sheet of frames every 20 s, frames at 5 random caption moments, whisper the
   final audio in 3 parts. Fix anything wrong and rebuild before posting.
9. Thumbnail: `SPP=40 python3 long/engine.py thumb <shot>` + big 3-4 word text (PIL), 1280x720 jpg.
10. Host: `git checkout --orphan media-tmp`, keep only the new full.mp4 + teaser.mp4 (+ thumb) under media/, commit,
    `git push -f origin media-tmp:media`. Raw URL: https://raw.githubusercontent.com/emelio-18/blockton-videos/media/media/<file>.
    Back on main: commit the src + episode log.
11. Buffer (org 6b1744f496e194e446833873): YouTube "Old Blockton" 6b1745805ead0a865d4ea149 -> type regularVideo, title, categoryId "24",
    madeForKids false, privacy public, notifySubscribers true, dueAt 20:00 -05:00. TikTok "blockton3" 6b1745c05ead0a865d4ea752 -> teaser,
    same time. YouTube allows ~3 posts / 24 h; if Buffer says daily limit, move it later.
    Since Dec 31 2026 Buffer's Free plan refuses automatic YouTube publishing: try schedulingType automatic first; if it says
    "not available on the Free plan", create the YouTube post with schedulingType notification (Buffer pings Stan at 20:00 to tap publish)
    and tell him. TikTok automatic still works.
12. SendUserMessage to Stan: titles + descriptions (YouTube, TikTok, Instagram), pinned comment, thumbnail file, links once live.
