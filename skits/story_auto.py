"""Daily "In THIS town..." story series for Spawn Point (Mochi 2026-12-06: "start making stories").

Claude writes original 2-part town-rule stories with Barry and the cast; each beat picks one of a few camera setups
that are already known to frame well. Every episode is rendered by skits.story, reviewed (median of 3 >= 8, the skit
bar Mochi chose) and posted. A rejected episode is set aside and the next one is made, until one passes.

    python -m skits.story_auto [--dry-run]
"""
from autoclip.usage import log_usage
import argparse
import datetime as dt
import json
import re
import os
from typing import Literal

import yaml
from pydantic import BaseModel, Field

from skits import story
from autoclip.caching import cached_system

ROOT = story.ROOT
STATE = os.path.join(ROOT, "state", "roblox-stories.json")

# Camera setups: scene, camera (frame_w, floor_frac, cam_x), optional alternate camera for a cut, and slots
# (x, z, turn) filled in order by the beat's characters. Positions come from reviewed Part 1 / Part 2 shots.
SETUPS = {
    "shop_counter": dict(scene="shop", cam=(9.4, 0.80, 0.6), alt=(5.2, 1.0, 3.0),
                         slots=[(-1.6, -5.0, 16), (2.5, -0.4, -22)], barry_first=True),
    "shop_barry_closeup": dict(scene="shop", cam=(5.6, 1.10, -1.0), push=0.6, slots=[(-1.0, -5.0, 10)], barry_first=True),
    "shop_customer_closeup": dict(scene="shop", cam=(5.4, 1.02, 2.4), push=0.5, slots=[(2.4, -0.4, -24)]),   # -0.9 reached into the counter
    "street_solo": dict(scene="spawn", cam=(8.2, 0.90, -8.3), push=0.6, slots=[(-8.3, 0.0, 0)]),
    "street_two": dict(scene="spawn", cam=(9.4, 0.86, -8.3), push=0.5, slots=[(-6.2, 0.0, -12), (-10.5, -0.4, 20)]),  # 12-24: the deep stagger read as two bodies fused
    "street_crowd": dict(scene="spawn", cam=(11.2, 0.86, -8.3), push=0.2,   # 12-24: push 0.6 zoomed the side faces into the crop
                         slots=[(-8.3, 0.2, 0), (-11.6, -2.2, 26), (-5.0, -2.2, -26)]),
    "obby_two": dict(scene="obby", cam=(9.6, 0.86, 0.0), alt=(7.0, 0.92, -1.6), slots=[(2.2, 0.0, -14), (-2.2, 0.0, 18)]),
    "market_two": dict(scene="trade", cam=(9.4, 0.86, 0.0), slots=[(2.2, 0.0, -18), (-2.2, 0.0, 18)]),
    # more places (Mochi 2026-12-07: "we're reusing too many scenes")
    "bedroom_solo": dict(scene="bedroom", cam=(8.2, 0.88, 0.0), push=0.6, slots=[(0.0, 0.0, 0)]),
    "bedroom_two": dict(scene="bedroom", cam=(9.6, 0.86, 0.0), push=0.4, slots=[(2.1, 0.0, -16), (-2.1, 0.0, 16)]),
    "classroom_two": dict(scene="classroom", cam=(9.8, 0.86, 1.0), push=0.4, slots=[(3.1, 0.0, -14), (-1.1, 0.0, 16)]),
    "classroom_crowd": dict(scene="classroom", cam=(11.2, 0.86, 1.0), push=0.2,
                            slots=[(1.0, 0.2, 0), (-2.3, -2.0, 22), (4.3, -2.0, -22)]),
    "home_two": dict(scene="home", cam=(9.6, 0.86, 0.0), push=0.4, slots=[(2.1, 0.0, -16), (-2.1, 0.0, 16)]),
    "forest_solo": dict(scene="forest", cam=(8.2, 0.88, 0.0), push=0.6, slots=[(0.0, 0.0, 0)]),
    "forest_two": dict(scene="forest", cam=(9.6, 0.86, 0.0), push=0.5, slots=[(2.1, 0.0, -16), (-2.1, 0.0, 16)]),
    "castle_two": dict(scene="castle", cam=(9.8, 0.86, 0.0), push=0.5, slots=[(2.1, 0.0, -16), (-2.1, 0.0, 16)]),
    "castle_crowd": dict(scene="castle", cam=(11.2, 0.86, 0.0), push=0.2,
                         slots=[(0.0, 0.2, 0), (-3.3, -2.0, 22), (3.3, -2.0, -22)]),
}
CAST = ["barry", "kevin", "mia", "slayer"] + [f"townie{i}" for i in range(1, 9)]   # townies: silent one-shot townsfolk
EXPR = ["neutral", "happy", "sad", "shocked", "angry", "smug"]
ACTIONS = ["", "shake", "walk_in", "walk_out", "nod", "jump", "fall", "dance", "wave", "facepalm", "spin", "cheer", "cry",
           "run", "point", "show", "look_phone", "check_time", "think", "scared", "sneak", "bow",
           "punch", "hit", "knockback", "throw", "sword", "chop", "push", "eat", "zombie", "magic",
           "pickup", "fight",
           "sleep", "open", "carry", "plant", "ouch", "fix", "get_up", "hide", "block", "strut"]
PROPS = ["", "phone", "egg", "clock", "sword", "book", "cup", "key", "coin", "letter", "gift", "flashlight", "trophy",
         "wand", "map", "ball", "pizza",
         "cake", "photo", "burger", "balloon", "camera", "money",
         "jar", "flower", "cookie", "bag", "bottle", "bucket", "rock", "fish", "teddy", "potion"]

SYSTEM = """You write "In THIS town...", a narrated Roblox-style animated story series for YouTube Shorts and TikTok
on the channel Spawn Point. Your stories must be FAST, EMOTIONAL and GRIPPING. Mochi's verdict on the last slow
one: "the pace was too slow, it wasn't interesting to listen to or watch, and it lacked emotion."
(Research: /mnt/project-files/roblox-channel/reports/Roblox story pacing and emotion.md, 2026-12-07.)

THE MODEL TO BEAT (a 1.3M-view story Mochi picked, summarised, never copy it): "In this world, everyone can upgrade
their Iron Man suit. Except me. Mine was an old, rusty suit called Mark Zero." Within 25 seconds: he walks while
everyone flies, the bully mocks him, his flight button lifts him two inches; the final exam decides the town's hero
and failing means losing your suit forever; his grandpa died and the suit is all he left him. Then: rivals scan
elements and get flashy powers with slapstick chaos (rockets into the ceiling, sprinklers, a wave hits the wrong
kid); his own upgrades "succeed" but nothing happens, three times. At the exam the bully's arrogance starts a
landslide, every rival fails, a rival falls in its path; the hero shields him with his rusty suit: "Come on, Mark
Zero! Just work once." His helmet flashes: "Worthy pilot detected." Cut. About 270 words per minute, a new event
every 2 seconds, about 40% dialogue, zero dead air.

WHAT EVERY STORY NEEDS
- Hook in the first line (12 words or fewer): the town rule and the exception, "In THIS town, everyone X. Except
  Kevin." or another rule-with-a-cost shape. Conflict by second 4.
- An underdog hero (usually kevin) with a concrete WANT, a ticking STAKE ("if you fail, you lose X forever", "by
  midnight") and a personal WOUND that makes us care (the last thing a grandparent left, the friend who moved away,
  being the only one who never got X). Show the wound in one plain line, never milk it.
- A rival who mocks the hero in short, sharp spoken lines (slayer or mia, or a named townsperson in narration).
- Escalation joined by "but" and "so", never "and then". Something new happens every line: an event, a joke, a
  reveal or a reaction. Slapstick, visual chaos and reactions the animation can show.
- A running gag that fails three times (each time bigger and funnier), then pays off.
- The turn: the hero does something brave or kind for someone else (often the rival) at a cost, and THAT unlocks the
  payoff. Earned, set up by a detail planted early. Emotion comes from action and dialogue, never from the narrator
  naming a feeling ("he felt sad" is banned; show the silence, the dropped head, the line he can't finish).
- End every part on a sharp cliffhanger or a power-up moment, never a moral, a summary or a quiet fade.

BARRY AND THE UNIVERSE
- Every story happens in a numbered town. Barry the British shopkeeper NPC is in every town, dry and kind, slowly
  drifting off script. Give him at least one line per part, often the turning-point tool or clue (he sells the
  odd item, knows the rule's real reason, says one line that lands). Drop at most one mystery clue per story.
- Cast: kevin (kevin2013, sweet hopeful noob kid, usually the hero), mia (MiaTradez, smooth trader, frenemy),
  slayer (xX_SLAYER_Xx, arrogant tryhard, the usual rival). Never use Town 28.

FORMAT
- 2 or 3 parts. Each part is a mini story of 45 to 65 seconds: 18 to 28 beats, 150 to 210 spoken words.
  One short sentence per beat (4 to 14 words). Plain words a text-to-speech voice reads well; no emojis or
  symbols in "say".
- About 35 to 45% of beats are spoken by a character (voice kevin, mia, slayer or barry, and that character must be
  in the beat's chars). The rest is the narrator in first or third person, punchy and fast.
- Part 1: hook, want, stakes, wound, first failures; end on a cliffhanger. Middle part (if 3): escalation and the
  worst moment. Final part: the turn and the payoff, then one last surprising line (Barry's off-script clue is
  ideal). Parts 2 and 3 open with a 1-line recap written as a hook ("I had one rusty suit and one day to fix it.").
- Titles: part 1 starts with "In THIS town," and states the rule (under 70 characters, one emoji max at the end).
  Later parts use the same title plus " (Part 2)" or " (Part 3)".
- Mood per beat (it changes the voice and pacing): calm, tense, sad, excited, funny, shocked, whisper, angry,
  hopeful. Vary it: a sad beat right before the turn, excited or shocked for chaos, whisper for secrets.
- Original stories only: never copy a real creator's story, never mention real YouTubers or brands like Marvel, no
  gore, no real violence, no romance, nothing mean about real people. Safe for teens. Invent a NEW premise that
  doesn't resemble any already posted (list below).
- MONTAGE FIRST (watch log 2026-12-15: 12 hits at 3.7M-17.4M views all work this way). The first 6-10 beats
  are a fast montage that SHOWS the town's rule working: every beat is a NEW vignette, a new place and usually a
  new person (townie1..townie8 are silent townsfolk you can cast: the mayor, a gym bro, a mailman, a grandma; the
  narrator says who they are), each doing ONE clear action that proves the rule, with an fx that draws it on
  screen (coins = "+$1" pops for a money rule, confetti/glitter, lightning, ice, fire, hearts, stars, speedlines on
  the hook word). Example: "In this town, every time someone says your name, you get $1." -> the mayor in a
  street shot (coins) -> a gym bro flexing (coins) -> a kid on a scooter (coins) -> then the hero, who has the one
  name nobody says. Show the gag, never just say it: "tall" is a low angle up the dad; "the twins can't stand each
  other" is a tight two-shot. Then the story follows the hero in short scenes of 2-3 beats. Townies never speak.
- PLACES. For each beat choose a setup and fill its characters in order:
  shop_counter [barry, customer], shop_barry_closeup [barry], shop_customer_closeup [one character],
  street_solo [one], street_two [main, other], street_crowd [main, left, right] (town square),
  bedroom_solo [one], bedroom_two [main, other], classroom_two [main, other], classroom_crowd [main, left, right],
  home_two [main, other] (living room and kitchen), forest_solo [one], forest_two [main, other] (campsite),
  castle_two [main, other], castle_crowd [main, left, right] (castle courtyard), obby_two [main, other] (floating
  sky islands), market_two [main, other]. Tell it in SCENES like a real
  film: stay in one place for a run of 2 to 4 beats, then move on for a reason the viewer sees (someone walk_out
  or run, then walk_in at the next place). Use 4 to 6 places per part (Mochi 2026-12-14: "not much scenes and not
  much going on, people will swipe"); never hop back and forth between places beat by beat.
  Vary the setup inside a scene instead (forest_two -> forest_solo on the speaker -> forest_two). Barry's shop shots
  are his cutaways: use them only when Barry is really in the scene. KEEP THE BACK HALF ALIVE (sample 3, 12-24:
  20 seconds of Kevin alone in one forest lost the viewer): after the midpoint, never more than two solo beats in a
  row; the hero is with someone (a rival, a friend, Barry, the crowd) and the place changes at least twice more
  before the end. Close-ups for reactions, dialogue and the twist.
  night=true for dark or scary stretches. Mark the single biggest reveal per part with twist=true.
- MOVEMENT AND OBJECTS. Nobody just stands there: EVERY beat gives the main character an action and most beats give
  one to everyone else too, and something physical happens at least every other beat: a chase (run), a fall, a
  jump, a scare, an object shown to camera, a door slam, an explosion (actions list, in
  the same order as chars): jump, fall, dance, wave, facepalm, spin, cheer, cry, run, point, show (holds the prop up
  to camera), look_phone, check_time, think, scared, sneak, bow, shake, walk_in, walk_out, nod, and real
  animated moves (Mochi 2026-12-15 wants actual action): punch, fight (a hook), hit (gets hit), knockback (sent
  flying back), throw, sword (a combo), magic (casts a spell), push, eat, chop, pickup, zombie
  (zombie walk), sleep (lies down asleep, eyes shut), open (opens a chest or box), carry (walks carrying the held prop),
  plant (kneels to plant something), ouch (hit on the head), fix (kneels and repairs), get_up (gets up off the
  floor), hide (cowers), block (guards), strut (a proud walk). Use the animated moves for the hook, the conflict and the climax: someone gets knocked back, a
  sword fight, a spell, a dash under a closing door. Use objects the story
  is about, held in hand (holds list, same order): phone, egg, clock, sword, book, cup, key, coin, letter, gift,
  flashlight, trophy, wand, map, ball, pizza, cake, photo, burger, balloon, camera, money, jar, flower, cookie, bag,
  bottle, bucket, rock, fish, teddy, potion. SHOW WHAT YOU SAY: whenever a line names a thing someone could hold,
  someone holds it in that beat; never name an object that isn't on that list or in the place itself (the reviewer
  fails a story whose narration names a jar or a flower nobody can see). Give a prop only when it matters to that beat, and never the same
  prop to two characters in one beat (a flashlight in every hand looks like a glitch). If the story centres on an
  object, choose one from this list so it is on screen (the egg in an egg story, a phone for a call, a clock for a deadline) and keep it in the hero's hand in
  most beats.
- ONE CLEVER IDEA (Mochi's reference, @onyxhim "if you lose he EATS you", 611k plays, 39 s): the whole part turns on
  one smart loophole in the town's rule (the hero props a mirror in front of a monster that never loses a staring
  contest, so it stares at itself forever), then a short time jump showing the funny aftermath (pigeons on its head,
  Christmas lights on it), and a quotable last line that flips the rule ("It still hasn't lost a game. It's just
  been winning this one for three years."). Short lines, about 6-9 words each, every line its own picture: a face, a
  prop, a reaction, the crowd. Show the key prop big and early.
- ONLY WHAT WE CAN DRAW (12-24 reviews: "the caption says GRANDMA but the frame shows Kevin", "nothing shows the
  monster"). The video has blocky people, the held props listed below and the fx list, nothing else: no monsters,
  shadows, ghosts, giants, dragons, pets or toys that move by themselves, and no growing or shrinking. Pick premises
  that play out as PEOPLE DOING THINGS (a rule about money, names, jobs, talking, food, school, time). A threat is a
  person (Slayer, a townie as the bully or the boss). Whenever a line names a townsperson (the mayor, Grandma, a
  mailman), that townie is in that beat's chars; the narrator never names someone the shot doesn't show.
- ONE CALM CATCHPHRASE THAT PAYS OFF BIGGER (Mochi's 12-27 reference, 818K views: a calm hero says "Give it a
  second..." three times and each payoff is a bigger shot). Give the hero one short, calm catchphrase (expr smug) that
  comes back 3 times; every time, the very next beat pays it off on screen with fx "impact" (then "explosion", then
  "thunder" for the biggest), and the people around react with expr shocked. Keep the hero calm and smug while
  everyone else panics.
- ONE SHOWSTOPPER MOMENT (Mochi's 12-27 Instagram reference: a hero raises a pocket watch and time stops). Once
  per story, at the biggest turn, the hero (hold "clock", expr smug, a calm line) uses fx "timestop": the sky goes
  night blue, a giant glowing clock opens above, everyone else (expr shocked) freezes mid-move and bursts into gold
  sparks. Put 2+ other people in that beat so there is a crowd to freeze. Use it at most once.
- WHAT THE 25 BIGGEST "IN THIS TOWN" STORIES SHARE (12-27 study, 78K-39.9M views): (1) ONE PERSON TO LOSE: Barry
  cares about one person (Kevin, Mia or a named townie) and the twist is about that person, not the magic. (2) PLANT
  THE ENDING IN THE FIRST THIRD: the thing that saves the day is shown or said early as a throwaway (a habit, a
  smudge on a tag, a measurement) and pays off at the end. (3) PROVE THE RULE ON 2-3 OTHER PEOPLE FIRST, one short
  beat each, one of them funny. (4) THE HERO WINS WITH HIS ODD HABIT (the polite one wins by being polite). (5) ONE
  REPEATED LINE WHOSE MEANING CHANGES: the hero's calm line from the catchphrase rule starts ordinary and means
  something new at the end. (6) FINISH EVERY PART: each part has its own ending; the last line may open the next.
  (7) SHOW THE RULE'S EFFECT AS A NUMBER: when the rule builds up on someone, use count with a percent ("20%", "60%")
  on the beats where it rises, and keep that person's expr and prop the same between shots. (8) PLANT 3-4 SMALL
  ODDITIES AS JOKES BEFORE THE TWIST (a clock that's always 5 minutes fast, a customer who never blinks), and the
  twist explains them. Show the hero's flaw early; it is what wins. (9) ONE NUMBER OR OBJECT THAT KEEPS COMING BACK (nine
  counts, three bells, level ten), shown big each time; and a colour mood that turns once: warm before the loss,
  cold night after it (mood and night on those beats), warm again only at the ending.
- EVERY ACTION IN A LINE IS SHOWN. If a line says someone jumps, runs, falls, throws, eats, hides or points, that
  person is in the beat doing that move (actions). If no move on the list shows it, rewrite the line.
- PEOPLE, NOT A LECTURE. At least half the beats are characters talking to each other, each line answering or
  reacting to the last (a question, a dodge, a joke back, an interruption), in their own voice: Kevin is eager and
  clueless, Slayer cocky, Mia sharp and kind, Barry dry. The narrator links scenes; the characters carry the feeling.
- SHOW IT, DON'T JUST SAY IT. When the line describes something happening, tag the beat's fx so the viewer SEES and
  HEARS it: flicker (lights flicker), blackout (lights go out), thunder (flash + rumble), rain, shake (ground/screen
  shakes), door_slam, phone_ring, alarm (red flashing), glitch (the world glitches), smoke, sparkle (magic), explosion,
  spotlight (everything dark but the hero). If the narrator says "the lights started flickering", that beat MUST have
  fx "flicker". Use fx on about half of the beats, always on the hook, the turn and the twist. Never describe an
  event the video can't show without tagging it.
- GRAPHICS (watch log session 2: the 111M and 65M "HUSS" videos and the 10M "100 blocks a day" hit lean on cheap
  on-screen graphics). When a number, a time or a place matters, put it on screen: count = a big popping NUMBER over the
  scene, digits only with an optional $, sign or K/M ("100", "-40", "$1,000", "12M"; never words), sign = a red banner that flashes the place or
  time for a second ("LUNCH", "TOWN HALL", "DAY 7", "3 DAYS LATER"). Use count on the beats where the rule's number changes, sign when a montage
  jumps to a new place or a time skip. Each on at most a third of the beats.
- WHAT SEPARATES HITS FROM FLOPS (watch log session 6: a creator compared 45 hits with 16 flops from the same
  channels; same look, same cutting, only the story differed). (1) The rule fits in one sentence, is said in the first
  3-4 seconds, and by second 10 the viewer knows the PRICE of breaking it. (2) A kid-sized fear or wish (a monster,
  something that sounds exactly like your mom, being the weakest kid in school), never grown-up sadness like grief or
  getting old. (3) The hero is weak and wins BECAUSE of that weakness (the kid with snail powers is the only one who
  can stick to the wet cliff). (4) SHOW the twist in one picture (no breath comes out of dad's mouth in the cold),
  never explain it in three sentences. And let it ESCALATE: a street, then the town, then the kingdom or the world.
- EVERY LINE INVENTS (watch log session 4: Gelo's 17.5M "nobody steps on the ground" against 1K copycats with the
  same captions and counters). Never restate the rule: each montage line shows a NEW invention the town made to live
  with it (houses joined by rope bridges, grandma shops by zipline, the mailman delivers by fishing rod, the dog has
  four stilts). And plant a MYSTERY early ("they say the ground is alive") that the twist pays off with something
  big the viewer can see (the town is on a sleeping giant).
- A HERO PEOPLE REMEMBER (the 111M video): the hero has one signature thing (a prop they always carry, one look)
  and a one- or two-word shout that is the running gag, said on a hard cut with fx speedlines each time.
"""


FX = ["", "flicker", "blackout", "thunder", "rain", "shake", "door_slam", "phone_ring", "alarm", "glitch", "smoke",
      "sparkle", "explosion", "spotlight", "coins", "confetti", "lightning", "speedlines", "hearts", "ice", "fire",
      "stars", "impact", "timestop"]


class Beat(BaseModel):
    say: str
    voice: Literal["narrator", "barry", "kevin", "mia", "slayer"] = "narrator"
    mood: Literal["calm", "tense", "sad", "excited", "funny", "shocked", "whisper", "angry", "hopeful"] = "tense"
    setup: Literal[tuple(SETUPS)]  # type: ignore[valid-type]
    chars: list[Literal[tuple(CAST)]]  # type: ignore[valid-type]
    exprs: list[Literal[tuple(EXPR)]] = Field(default_factory=list)  # type: ignore[valid-type]
    action: Literal[tuple(ACTIONS)] = ""  # type: ignore[valid-type]   (the first character's action)
    actions: list[Literal[tuple(ACTIONS)]] = Field(default_factory=list)  # type: ignore[valid-type]  per character
    holds: list[Literal[tuple(PROPS)]] = Field(default_factory=list)  # type: ignore[valid-type]  prop in each hand
    fx: Literal[tuple(FX)] = ""  # type: ignore[valid-type]   what happens on screen in this moment
    sign: str = ""   # optional banner up top: a place or time label, 1-2 words ("LUNCH", "DAY 7", "TOWN HALL")
    count: str = ""  # optional big popping number over the scene, digits only ("100", "-40", "12M", "$1,000")
    night: bool = False
    twist: bool = False


class Part(BaseModel):
    title: str
    description: str
    beats: list[Beat]


class Story(BaseModel):
    parts: list[Part]
    tags: list[str]


class Batch(BaseModel):
    stories: list[Story]


JUDGE = """You are the head writer of a viral animated Shorts channel. Two story drafts follow (A and B). Pick the one
more likely to keep a teenage viewer watching to the end AND make them feel something, judged on: hook in the first
line; a hero with a clear want, a ticking stake and a personal wound; constant escalation (something new every line,
no filler, no "and then"); jokes and slapstick that are actually funny and visual; an earned emotional turn set up
by an early detail; a sharp cliffhanger or payoff at the end of each part; specific, fresh details instead of stock
tropes; clear to people who don't play Roblox. Penalise slow narration, narrators naming feelings, morals and safe
endings, and long or wordy lines. Ignore length otherwise. Answer with the letter only: A or B."""


def _story_text(st) -> str:
    out = []
    for pi, p in enumerate(st.parts):
        out.append(f"--- {p.title}")
        out += [f"{b.voice.upper()} ({b.mood}): {b.say}" for b in p.beats]
    return "\n".join(out)


def _rank(client, cfg, stories) -> list:
    """Round-robin pairwise judging, both orders (research: pairwise beats 1-10 scores, which reward bland text)."""
    wins = [0] * len(stories)
    texts = [_story_text(s) for s in stories]
    for i in range(len(stories)):
        for j in range(len(stories)):
            if i == j:
                continue
            try:
                r = client.messages.create(model=cfg.get("judge_model", "claude-sonnet-5-5"), max_tokens=400, system=cached_system(JUDGE),
                                           messages=[{"role": "user", "content": f"A:\n{texts[i]}\n\nB:\n{texts[j]}"}])
                log_usage(r, "skits.story_auto._rank")
                pick = next((c.text for c in r.content if getattr(c, "type", "") == "text"), "A").strip().upper()[:1]
            except Exception as e:  # noqa: BLE001 - judging is a bonus, never block writing
                print(f"judge failed ({type(e).__name__}); keeping writer order")
                return stories
            wins[i if pick == "A" else j] += 1
    order = sorted(range(len(stories)), key=lambda k: -wins[k])
    print(f"script judge wins: {wins} -> order {order}")
    return [stories[k] for k in order]


def _split_long(p: dict, max_words=215) -> list[dict]:
    """A part that would run past ~70 s is cut in two at the most suspenseful beat near the middle."""
    words = sum(len(b["say"].split()) for b in p["beats"])
    if words <= max_words or len(p["beats"]) < 16:
        return [p]
    n = len(p["beats"])
    cands = range(n // 2 - 3, n // 2 + 4)
    cut = max(cands, key=lambda k: (p["beats"][k - 1]["say"].rstrip()[-1:] in "?!") * 10 - abs(k - n // 2)) 
    return [dict(p, beats=p["beats"][:cut]), dict(p, beats=p["beats"][cut:])]


def write_batch(cfg, state, n=None) -> list[dict]:
    """Write n stories, rank them with the pairwise script judge, queue the best two (Mochi 2026-12-07).
    2026-12-30, to save credit: two drafts instead of three (config story_drafts brings the third back). Each draft is a
    full Opus story, and both of two are queued anyway, so the judge only sets their order."""
    n = int(n or cfg.get("story_drafts", 2))
    import anthropic
    client = anthropic.Anthropic()
    done = [p["title"] for p in state["posted"][-60:]]
    stories = []
    for k in range(n):        # one story per call: three in one reply ran out of tokens (2026-12-07)
        avoid = "\n".join(done + [f"(just written) {st.parts[0].title}" for st in stories]) or "(none)"
        try:
            resp = client.messages.parse(
                model=cfg.get("writer_model", "claude-opus-5-5"), max_tokens=20000, output_config={"effort": "medium"},
                system=cached_system(SYSTEM), output_format=Story,
                messages=[{"role": "user", "content": "Write 1 new multi-part story with a premise, hero wound and set "
                           "piece unlike anything below. Episodes already posted or written:\n" + avoid}])
            log_usage(resp, "skits.story_auto.write_batch")
        except Exception as e:  # noqa: BLE001 - one bad draft shouldn't sink the batch
            print(f"writer draft {k + 1} failed: {type(e).__name__}: {str(e)[:200]}")
            continue
        if resp.parsed_output and resp.parsed_output.parts:
            stories.append(resp.parsed_output)
    stories = _rank(client, cfg, stories)[:2]
    out = []
    for si, st in enumerate(stories):
        sid = dt.datetime.now(dt.timezone.utc).strftime("%Y%m%d%H%M") + f"-{si}"
        parts = []
        for p in st.parts[:3]:
            if 10 <= len(p.beats) <= 34:
                parts += _split_long(dict(title=p.title, description=p.description, beats=[b.model_dump() for b in p.beats]))
        parts = parts[:3]
        base = parts[0]["title"].split(" (Part")[0] if parts else ""
        for pi, p in enumerate(parts):
            title = base if pi == 0 else f"{base} (Part {pi + 1})"
            out.append(dict(story=sid, part=pi + 1, parts=len(parts), title=title, description=p["description"],
                            tags=st.tags, beats=p["beats"]))
    return out


class Staging(BaseModel):
    setup: Literal[tuple(SETUPS)]  # type: ignore[valid-type]
    chars: list[Literal[tuple(CAST)]]  # type: ignore[valid-type]
    exprs: list[Literal[tuple(EXPR)]] = Field(default_factory=list)  # type: ignore[valid-type]
    actions: list[Literal[tuple(ACTIONS)]] = Field(default_factory=list)  # type: ignore[valid-type]
    holds: list[Literal[tuple(PROPS)]] = Field(default_factory=list)  # type: ignore[valid-type]
    fx: Literal[tuple(FX)] = ""  # type: ignore[valid-type]


class Restaged(BaseModel):
    beats: list[Staging]


def restage(cfg, ep) -> dict:
    """Episodes written before the new places/props/actions get re-staged (same words, new camera, acting, objects)."""
    import anthropic
    lines = "\n".join(f"{i + 1}. {b['voice'].upper()}: {b['say']}  [now: {b['setup']} {b['chars']}]" for i, b in enumerate(ep["beats"]))
    try:
        r = anthropic.Anthropic().messages.parse(
            model=cfg.get("writer_model", "claude-opus-5-5"), max_tokens=12000, output_config={"effort": "low"},
            system=cached_system(SYSTEM), output_format=Restaged,
            messages=[{"role": "user", "content": "Re-stage this already-written part. Keep the words; for every beat (same "
                       f"count, same order: {len(ep['beats'])}) choose setup, chars (the speaker must be in chars), exprs, "
                       "actions, holds and fx following the PLACES, MOVEMENT AND OBJECTS and SHOW IT rules.\n" + lines}])
        log_usage(r, "skits.story_auto.restage")
        st = r.parsed_output.beats if r.parsed_output else []
    except Exception as e:  # noqa: BLE001
        print(f"restage failed ({type(e).__name__}); keeping the old staging")
        return ep
    if len(st) != len(ep["beats"]):
        print(f"restage returned {len(st)} beats for {len(ep['beats'])}; keeping the old staging")
        return ep
    beats = [{**b, **x.model_dump()} for b, x in zip(ep["beats"], st)]
    print(f"restaged: {sorted({b['setup'] for b in beats})}")
    return {**ep, "beats": beats, "restaged": True, "restaged_fx": True}


def _no_lonely_runs(src: list[dict]) -> list[dict]:
    """Sample 3 and 5 (12-24): the back half was Kevin alone, centred, facing the camera, shot after shot. In a run of
    solo beats, the second solo beat in the back half (the third anywhere) gets the last other speaking character
    beside the hero (the place's two-shot, reacting with a nod). Where that can't work (no two-shot, nobody yet, the
    bedroom), the shot goes wide with the hero off centre (_wide)."""
    out, run, recent, half, who = [], 0, [], len(src) // 2, None    # recent: (beat index, character)
    for i, b in enumerate(src):
        b = dict(b)
        chars = [c for c in dict.fromkeys(b.get("chars") or []) if c in CAST]
        place = b["setup"].rsplit("_", 1)[0]
        solo = len(chars) == 1 and b["setup"].endswith(("_solo", "_closeup"))
        run = run + 1 if (solo and chars[0] == who) else (1 if solo else 0)   # shot / reverse shot is not lonely
        who = chars[0] if solo else None
        # 12-24 fresh test (3/10): "most frames are one character standing still in the centre". Any second solo
        # beat in a row now gets company, and in the back half every solo beat except a close-up does
        limit = 1 if (i >= half and not b["setup"].endswith("_closeup")) else 2
        if run >= limit and chars and chars[0] != "barry":
            two = place + "_two"
            mate = next((c for j, c in reversed(recent) if c != chars[0] and i - j <= 4), None)
            moving = (b.get("actions") or [b.get("action", "")])[0] in ("walk_in", "walk_out", "run", "sneak", "strut", "carry", "zombie")
            if two in SETUPS and place != "bedroom" and mate and not moving:   # a walker ran into the mate (sample 6)
                last_other = mate
                b["setup"] = two
                b["chars"] = chars + [last_other]
                b["exprs"] = list(b.get("exprs") or [])[:1] + ["shocked" if b.get("mood") in ("tense", "shocked") else "neutral"]
                b["actions"] = list(b.get("actions") or [b.get("action", "")])[:1] + ["nod"]
            else:
                b["_wide"] = True
            run = 0
        if len(b.get("chars") or []) == 1 and not b.get("_wide"):
            b["_third"] = True          # a lone character stands on a third of the frame, not dead centre
        recent += [(i, c) for c in chars if c != "barry" and not c.startswith("townie")]
        out.append(b)
    return out


# Townsfolk the writer names ("Grandma", "the mayor"). 12-24 review: "an unidentified character in a purple cap appears
# with no context" and "the caption says GRANDMA but the frame shows Kevin". The first townie in a beat that names a
# role takes it for the whole episode, wears it as a Roblox-style name tag, and is put in any later shot that names it.
ROLES = {"grandma": "Grandma", "granny": "Grandma", "grandpa": "Grandpa", "mayor": "Mayor", "mailman": "Mailman",
         "gym bro": "Gym Bro", "teacher": "Teacher", "chef": "Chef", "doctor": "Doctor", "cop": "Cop", "police": "Cop",
         "mom": "Mom", "dad": "Dad", "baker": "Baker", "farmer": "Farmer", "coach": "Coach", "principal": "Principal",
         "nurse": "Nurse", "pizza guy": "Pizza Guy", "firefighter": "Firefighter", "neighbor": "Neighbor", "neighbour": "Neighbor"}
NAMED = {"barry": "barry", "kevin": "kevin", "mia": "mia", "slayer": "slayer"}


def _named(say: str) -> tuple[list[str], list[str]]:
    low = say.lower()
    roles = list(dict.fromkeys(v for k, v in ROLES.items() if re.search(rf"\b{k}('s)?\b", low)))
    names = [c for w, c in NAMED.items() if re.search(rf"\b{w}('s)?\b", low)]
    return roles, names


SAID_MOVES = [   # words in a line -> the move that shows it
    (r"jump(s|ed|ing)?|leap(s|t|ed)?|hop(s|ped)?", "jump"), (r"run(s|ning)?|ran|sprint(s|ed)?|dash(es|ed)?|race[sd]?", "run"),
    (r"fall(s|ing)?|fell|trip(s|ped)?|faint(s|ed)?|collapse[sd]?", "fall"), (r"punch(es|ed)?|smack(s|ed)?|slap(s|ped)?", "punch"),
    (r"throw(s|n)?|threw|toss(es|ed)?|hurl(s|ed)?", "throw"), (r"eat(s|ing)?|ate|bite(s)?|bit|chew(s|ed)?|munch(es|ed)?", "eat"),
    (r"cr(y|ies|ied)|sob(s|bed)?|weep(s)?|wept", "cry"), (r"wave[sd]?", "wave"), (r"points|pointed", "point"),
    (r"danc(e|es|ed|ing)", "dance"), (r"push(es|ed)?|shove[sd]?", "push"),
    (r"grab(s|bed)?|pick(s|ed)? up|snatch(es|ed)?", "pickup"), (r"bow(s|ed)?", "bow"), (r"cheer(s|ed)?|celebrat(e|es|ed)", "cheer"),
    (r"hide[sd]?|hid|cower(s|ed)?", "hide"), (r"spin(s)?|spun|twirl(s|ed)?", "spin"), (r"sneak(s|ed)?|snuck|tiptoe[sd]?", "sneak"),
    (r"shrug(s|ged)?|shake[sd]? (his|her|their) head", "shake"), (r"think(s)?|thought|wonder(s|ed)?", "think"),
]


def _said_action(say: str, cast: dict, scene: str) -> tuple[str, str]:
    """The move a line describes, and who makes it (whoever it names, else the first in the shot)."""
    low = say.lower()
    subj = "|".join(["he", "she", "they", "i", "we", "you"] + [re.escape(c) for c in cast])
    for pat, act in SAID_MOVES:      # only a person doing it ("Kevin falls", "she quickly hides"), not "night falls"
        m = re.search(rf"\b({subj})\s+(?:\w+ly\s+|just\s+|then\s+)?({pat})\b", low)
        if not m or (act == "fall" and re.search(r"\basleep\b", low[m.end():m.end() + 12])):
            continue
        if act == "jump" and scene == "shop":
            act = "cheer"
        who = m.group(1)
        return act, (who if who in cast else next(iter(cast)))
    return "", ""


def to_beats(ep) -> list[dict]:
    """Turn the writer's beats into skits.story beats with tested camera/cast positions."""
    beats, prev = [], None
    role_of: dict[str, str] = {}                  # townie -> role label
    look = ep.get("look") or ("golden" if sum(map(ord, ep.get("title", ""))) % 2 else "day")
    for i, b in enumerate(_no_lonely_runs(ep["beats"])):
        su = SETUPS[b["setup"]]
        chars = [c for c in dict.fromkeys(b["chars"]) if c in CAST]
        if b.get("voice") in CAST and b["voice"] not in chars:       # whoever speaks must be on screen
            chars.insert(0, b["voice"])
        roles, names = _named(b["say"])
        for r in roles:
            who = next((t for t, lab in role_of.items() if lab == r), None)
            if who is None:
                who = next((c for c in chars if c.startswith("townie") and c not in role_of), None)
                if who:
                    role_of[who] = r
            if who and who not in chars and len(chars) < len(su["slots"]):
                chars.append(who)        # the narration names them: show them
        for c in names:                  # same for a named regular, where the place has room
            if c not in chars and len(chars) < len(su["slots"]) and not (c == "barry" and su["scene"] != "shop"):
                chars.append(c)
        if su.get("barry_first"):
            chars = ["barry"] + [c for c in chars if c != "barry"]
        chars = chars[: len(su["slots"])] or ["kevin"]
        cast = {}
        for k, cid in enumerate(chars):
            x, z, turn = su["slots"][k]
            expr = (b["exprs"][k] if k < len(b["exprs"]) else "neutral")
            c = dict(x=x, z=z, expr=expr, arms=0, turn=turn)
            acts = list(b.get("actions") or [])
            act = acts[k] if k < len(acts) else (b["action"] if k == 0 else "")
            if act == "walk_in" and any(x.get("action") == "walk_in" for x in cast.values()):
                act = "wave"   # two walking in from the same side overlap at the frame edge: the second is already there
            if act == "jump" and su["scene"] == "shop":
                act = "cheer"  # 12-24 dry run: a jump in front of the counter read as Kevin standing on it
            if act in ("fall", "knockback", "sleep") and su["scene"] == "shop" and z <= -4.5:
                act = "ouch"   # behind the counter a fall laid the body across the counter top (12-29 plan check)
            if act == "nod":
                c.update(nod=12, nod_at=1.0)
            elif act:
                c.update(action=act, act_at=0.2 if act in ("shake", "walk_in", "walk_out", "jump", "fall", "spin") else 0.0)
            holds = list(b.get("holds") or [])
            if k < len(holds) and holds[k]:
                c["hold"] = holds[k]
            if cid in role_of:
                c["tag"] = role_of[cid]
            cast[cid] = c
        if not any(c.get("action") or c.get("nod") for c in cast.values()):
            act, who = _said_action(b["say"], cast, su["scene"])     # the line names a move nobody makes (12-29:
            if act:                                                  # 43% of skit reviews, "the action isn't shown")
                cast[who].update(action=act, act_at=0.2 if act in ("jump", "fall", "spin") else 0.0)
        cam = su["cam"]
        if b.get("_wide"):     # a wider, off-centre frame so a solo run doesn't repeat the same centred shot
            side = 1 if i % 2 else -1
            cam = (max(cam[0], 9.4), min(cam[1], 0.84), cam[2] + 1.4 * side)
        elif b.get("_third") and len(cast) == 1:
            side = 1 if i % 2 else -1
            cam = (cam[0], cam[1], cam[2] + cam[0] * 0.16 * side)
        beat = dict(say=b["say"].strip(), scene=su["scene"], cam=cam, cast=cast,
                    night=bool(b["night"] or re.search(r"\b(tonight|night|midnight)\b", b["say"] + " " + (b.get("sign") or ""), re.I)),
                    twist=bool(b.get("twist")), fx=b.get("fx", ""))
        for gk, gn in (("sign", 18), ("count", 12)):      # 2D graphics (watch log session 2)
            if (b.get(gk) or "").strip():
                beat[gk] = b[gk].strip()[:gn]
        if b["voice"] != "narrator" and b["voice"] in cast:
            beat["voice"] = b["voice"]
        beat["mood"] = b.get("mood", "")
        if su.get("alt") and b["setup"] != prev:
            beat["alt"] = su["alt"]
        if su.get("push"):
            beat["push"] = su["push"]
        prev = b["setup"]
        # sky mood for the whole episode (Mochi's 12-27 reference: golden-hour and aurora skies): about half the
        # episodes play at golden hour, and their night beats get an aurora
        if look == "golden":
            beat["sky"] = "aurora" if beat["night"] else "golden"
        beats.append(beat)
    beats[-1]["end"] = True
    beats[-1]["push"] = 1.0
    return beats


def load_state():
    if os.path.exists(STATE):
        return json.load(open(STATE))
    return {"queue": [], "posted": [], "rejected": []}


def save_state(s):
    os.makedirs(os.path.dirname(STATE), exist_ok=True)
    json.dump(s, open(STATE, "w"), indent=1, ensure_ascii=False)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--config", default="config.roblox.yaml")
    args = ap.parse_args()
    cfg = yaml.safe_load(open(os.path.join(ROOT, args.config)))
    state = load_state()
    os.makedirs(os.path.join(ROOT, "out"), exist_ok=True)
    tries = 0
    # A finish run (split or Studio render) has only that one recording; a QA block drops the part and the next
    # scheduled slot makes a fresh one, instead of re-rendering here without the render machines.
    attempts = 1 if os.environ.get("SKIT_STAGE") == "finish" else int(cfg.get("story_attempts", 3))
    if os.environ.get("STORY_FRESH") and os.environ.get("SKIT_STAGE") == "prep":   # test a writer change now
        fresh = write_batch(cfg, state)
        if fresh:
            state["queue"] = fresh + state["queue"]
            save_state(state)
    pick = int(os.environ.get("STORY_PICK") or 0)   # dry-run samples only: try a later queued part first
    if pick and os.environ.get("SKIT_STAGE") == "prep" and pick < len(state.get("queue", [])):
        state["queue"].insert(0, state["queue"].pop(pick))
        save_state(state)   # take 202612231041: the finish run reads the saved queue, so unsaved it titled the wrong part
    while tries < attempts:
        tries += 1
        if not state["queue"]:
            state["queue"] = write_batch(cfg, state)
            save_state(state)
            if not state["queue"]:
                print("writer returned no usable stories; skipping")
                return 0
        if not state["queue"][0].get("restaged_fx") and not any(b.get("fx") for b in state["queue"][0]["beats"]):
            state["queue"][0] = restage(cfg, state["queue"][0])
            save_state(state)
        ep = state["queue"][0]
        story.STORY.clear()
        story.STORY.update(title=f"PART {ep['part']}" if ep["parts"] > 1 else "",
                           next=f"PART {ep['part'] + 1}?" if ep["part"] < ep["parts"] else "",
                           beats=to_beats(ep))
        out = os.path.join(ROOT, "out", f"story-{ep['story']}-p{ep['part']}.mp4")
        story.render(out)
        from autoclip.outro import maybe_append, description_block
        out = maybe_append(out, cfg)       # giveaway end card while one is running (reviewed with the story)
        med, report = story.review_median(out)
        ok = med >= float(cfg.get("skit_pass_median", 8))
        print(f"QA reviewer: {'PASS' if ok else 'BLOCK'} - {report[:1500]}")
        if ok:                 # free staging check from the scene data: text over faces, clashing bodies, wrong person shown
            from skits import layout_gate

            def _staging():
                from skits import plan_check
                return plan_check.run(0, work=os.path.join(ROOT, "work"), text=True)
            held = layout_gate.problems("story", _staging, cfg)
            if held:
                ok, report = False, " | ".join(held)
        if not ok:
            print("::warning title=Story held by QA::" + report[:800])
            if not args.dry_run:
                drop = [e for e in state["queue"] if e["story"] == ep["story"]]  # a broken part 1 sinks its part 2
                state["queue"] = [e for e in state["queue"] if e["story"] != ep["story"]]
                state["rejected"] += [{**e, "qa": report[:1500]} for e in drop]
                save_state(state)
            continue
        if args.dry_run:
            print(f"dry run: would post {ep['title']}")
            return 0
        from autoclip import youtube
        yt = cfg["youtube"]
        nxt = f"\n\nPart {ep['part'] + 1} is next on the channel." if ep["part"] < ep["parts"] else ""
        desc = (ep["description"].strip() + nxt + "\n\nAnimated by Spawn Point. Not affiliated with Roblox Corporation.\n"
                "#Roblox #RobloxStory #Shorts" + description_block(cfg))
        tags = list(dict.fromkeys(ep["tags"] + ["roblox story", "in this town", "roblox animation"] + yt["base_tags"]))
        title = ep["title"] if "#shorts" in ep["title"].lower() else f"{ep['title']} #roblox #shorts"
        from scripts import rotation
        if not rotation.wait_for_gap("story"):   # another story or Short went out while this one rendered
            return 0
        vid = youtube.upload(out, title[:100], desc, tags, yt, synthetic_label=False)
        state["queue"].pop(0)
        state["posted"].append({"title": ep["title"], "story": ep["story"], "part": ep["part"], "youtube_id": vid,
                                "posted_at": dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")})
        save_state(state)
        print(f"uploaded https://youtube.com/shorts/{vid}")
        return 0
    print("::warning title=No story passed today::every attempt was held by QA; trying again next slot")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
