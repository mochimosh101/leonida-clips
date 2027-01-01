"""Barry's stories made with Grok Imagine (Mochi 2026-12-23: Grok makes 4-6 Barry stories a week).

Mochi 2026-12-24, after the first one: "It doesn't look like Roblox characters ... make it more like it and better and
exciting stories and hooks". So: classic blocky Roblox avatars, a cast that talks, a rival and a twist.

Claude writes a story as 10-14 shots with one to three spoken lines each. A browser session on the clipping VM makes one
picture and one 6 s clip per shot in grok.com (state/grok-jobs.json says what to make) and the VM uploads the files to the
branch grok/clips. This module checks every clip, asks for a redo of the bad ones, cuts each line to its own framing with
its own voice, captions and music, runs the same reviewer and pass mark as the other stories, and posts it on the story turn.

    python -m skits.grok_story CLIPS_DIR [--dry-run]

One call moves the current story as far as it can go: write -> clips -> cut -> ready -> posted. The state is in
state/grok-stories.json; the finished cut waits as CLIPS_DIR/ready-<id>.mp4. Grok never writes text or speaks.
"""
from autoclip.code_qa import paid_review_on
from autoclip.usage import log_usage
import argparse
import asyncio
import base64
import datetime as dt
import glob
import json
import os
import re
import subprocess
import tempfile
import traceback
from typing import Literal

import yaml
from pydantic import BaseModel, Field

from autoclip.caching import cached_system

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
STATE = os.path.join(ROOT, "state", "grok-stories.json")
JOBS = os.path.join(ROOT, "state", "grok-jobs.json")
W, H, FPS = 1080, 1920, 30
CAP_Y = {"top": 430, "mid": 900, "low": 1270}      # below a face in the middle of the frame; both clear of YouTube's own buttons and title
VOICES = {      # one voice per person, so a line of dialogue needs no "he said"; Barry also narrates
    "narrator": {"edge_voice": "en-GB-RyanNeural", "spare": "en-GB-ThomasNeural", "edge_rate": "+16%", "edge_pitch": "+0Hz", "colour": (255, 255, 255)},
    "barry": {"edge_voice": "en-GB-RyanNeural", "spare": "en-GB-ThomasNeural", "edge_rate": "+8%", "edge_pitch": "+6Hz", "colour": (150, 255, 140)},
    "kevin": {"edge_voice": "en-US-AndrewMultilingualNeural", "spare": "en-US-AndrewNeural", "edge_rate": "+16%", "edge_pitch": "+14Hz", "colour": (255, 226, 60)},
    "mia": {"edge_voice": "en-US-AvaMultilingualNeural", "spare": "en-US-AvaNeural", "edge_rate": "+14%", "edge_pitch": "+4Hz", "colour": (255, 160, 225)},
    "villain": {"edge_voice": "en-US-ChristopherNeural", "spare": "en-US-EricNeural", "edge_rate": "+4%", "edge_pitch": "-14Hz", "colour": (255, 120, 105)},
    "tiny": {"edge_voice": "en-US-ChristopherNeural", "spare": "en-US-EricNeural", "edge_rate": "+22%", "edge_pitch": "+90Hz", "colour": (255, 120, 105)},
    "woman": {"edge_voice": "en-US-JennyNeural", "spare": "en-US-AriaNeural", "edge_rate": "+14%", "edge_pitch": "+0Hz", "colour": (150, 220, 255)},
    "man": {"edge_voice": "en-US-GuyNeural", "spare": "en-US-BrianNeural", "edge_rate": "+14%", "edge_pitch": "+0Hz", "colour": (150, 220, 255)},
}
MIN_SPEED, MAX_SPEED = 0.55, 2.1
LEAD_IN = set("a an the my his her our their this that on in of to at with and so but or for from is was into than one".split())
MAX_CUTS = 3                  # free re-edits in one run before a person or a Grok session looks
BASE_PICTURE = "593fa6ab-9db7-4d06-901e-e7917cd93e4f"   # Barry with the talking face Mochi picked, in his street: every new picture is an edit of it
MAX_REDOS_PER_SHOT = 2
MAX_REDOS_PER_STORY = 10     # Grok's weekly limit is shared by every story; past this the story is dropped

STYLE = ("Same real Roblox Studio render as this picture: classic R6 Roblox avatars, smooth head with a flat printed 2D "
         "face, box torso, every arm and leg one single straight solid block with a flat end. Everyone keeps exactly the same "
         "design. Lit like an animated film: one strong light source, one cool and one warm colour, bright rim light on the characters, "
         "long shadows, soft haze, rich colour, wet ground mirrors the lights, background a little softer than the people. "
         "A whole living world fills the frame to the horizon: detailed ground, buildings or nature in the middle distance, more town and hills "
         "behind them, clouds in the sky. Never an empty plain, a blank backdrop or a floating edge. Vertical 9:16. No text, letters, signs or logos.")
QUIET = ("Whoever moves, moves with the whole body, like a well animated Roblox character: the weight shifts first, the torso leans and turns, the arms "
         "swing against it and the head follows a moment later. Never a stiff figure with only one arm moving. The limbs keep their solid block shape: they do not "
         "stretch, melt, grow fingers, come off the shoulder or hip, or pass through a body or an object. Whoever stands keeps both feet planted, "
         "with no sliding; whoever runs pushes off the ground with each foot. Clothes stay exactly the same, nothing is added. Nobody talks and faces stay flat printed. No music, no text. The action "
         "starts at once with a tiny wind-up, bursts fast, and is finished by second four; then dust and cloth settle. ")
CAMERA = {
    "hold": "The camera holds still.",
    "push_in": "The camera glides slowly and smoothly in towards the face.",
    "pull_back": "The camera pulls back and rises fast and smoothly, revealing how huge the place is.",
    "follow": "The camera flies along with the moving character, who stays in the middle of the frame the whole time.",
    "orbit": "The camera sits low and circles slowly and smoothly around the character.",
}

SYSTEM = """You write "In this town..." comedy story Shorts for Spawn Point. They look like a real Roblox game: classic
blocky avatars with printed faces that never move, so any character can speak at any time. Each shot becomes one still
picture and one silent 6-second clip made by an AI video generator. Your lines are laid over it with a different voice for
each person. The viewer decides in two seconds, so every line has to earn the next one.

STORIES COME IN PARTS. One town, one rule, one mystery, told in two or three Shorts. Every part has its own rival or problem that
is really beaten, so it is worth watching alone, and it ends on a picture that makes the next part impossible to skip.

WHAT THE BIGGEST SHORTS OF THIS KIND SHARE (25 of them studied, up to 40 million views)
- Barry has one person to lose, usually Kevin or Mia, and we see why he likes them before anything happens. The twist is about
  that person, not about the magic.
- The first line's rule holds a number or a thing that keeps coming back: three bells, a count to nine, level ten.
- Each part has one tender moment about that person, played straight: one quiet line, a face or an object close up, nothing exploding.
- The ending is planted in the first third, in plain sight, as a joke or a small habit.
- One short line, best of all a single word, comes back two or three times, and the last time it means something else.
- The rule is first proved on two or three other people, about three seconds each, one of them funny.
- Barry wins with the odd habit everyone laughs at: politeness, queueing, stale bread, never closing the shop.
- A new place or a new thing to see every few seconds, and the picture always shows the exact thing being said.
- Every part has its own real ending. Its last line opens the next part.
- The rule's exact wording holds the way out, and the last joke uses the same loophole on someone from the first minute.
- A stronger enemy is beaten through one visible flaw, and the camera shows the flaw before Barry uses it.
- When the rule works bit by bit, its mark stays on the same body part from shot to shot, so one glance tells how bad it is.
- When a rule has levels, each level has its own light colour, the same every time, so progress shows without a word.
- A choice everyone gets only once in their life makes every second count. Barry's small kind habit from the start wins it.
- A threat can grow by getting smarter instead of bigger: it asks the same question each time with a sharper follow-up, until it stops
  asking. Talk carries it, so it needs few effects. Show it in pieces first: a shoe, a hand, a shadow.
- The safe place can turn out to be the trap.
- Two sides, two colours: when a story has two camps, clothes, lamps and light show at a glance who belongs where.
- The answer was at home all along, the feared thing turns out kind or childish, or the whole town breaks the rule together. Use one.

ONE PART (80 to 100 seconds, 14 to 16 shots, 170 to 230 spoken words in total, so most shots carry two to four lines)
1. HOOK, first shot. One absurd town rule in 12 words or fewer, and right after it why Barry is the worst person alive to
   live under it. The rule has to be something you SEE happen to a body or an object at once.
   Model: "In this town, every lie makes you shorter. And I'm a salesman."
   Then, inside the first fifteen seconds, plant THE MYSTERY: one odd thing about this town that nobody can explain, shown and
   said in a few words, and left hanging. Model: hundreds of stone people stand in a queue. "Nobody knows what for."
2. PROOF. Two or three fast gags, each a new person and place. One shows the worst that can happen (someone is gone, and
   it is funny). One plants, as a throwaway joke, the exact detail that wins the ending.
   And one is BIG: the rule at a ridiculous scale, a whole hillside, a sky, an ocean.
3. RIVAL. By a third of the way in, somebody smug arrives who seems to be immune to the rule or to profit from it. He
   wants something Barry loves and sets a deadline: what is lost, and when.
   Halfway comes the FIRST TWIST: what Barry and the viewer believed is wrong, and things get worse. The second twist wins the part.
   Between them is the ACTION: two or three big set pieces in a row, a chase, a fall, a storm, a whole street in motion, each
   bigger than the last, with Barry trying something and failing.
4. CLUE. A small odd detail about the rival that a sharp viewer can solve before Barry does.
5. LOWEST POINT. Barry does the very thing the rule punishes, on purpose, in front of everyone. It looks like he lost.
6. TWIST. The punishment was the plan: the rule itself beats the rival, and shows what he really is.
7. BUTTON. Then two shots pay off an early joke, escalate it as far as it goes, and stop on the funniest word.
   Never a moral, never the words "part two", never a summary, never a line after the joke.
8. CLIFFHANGER, the last shot, except in the final part. The mystery from the start moves: something still turns, something dead
   answers, someone is not who we thought. One huge or creepy picture and one short calm line that opens a bigger question.
   Hold that picture in silence for a moment before or after the line. It has to be a real event, and the next part starts from it. The final part answers the whole mystery with a twist that was
   there to see in part one, and has no cliffhanger.
Every eight seconds or so the viewer gets a new reason to stay: a question, a turn, a threat that comes closer. Let them guess
wrong once.
The viewer sees the danger before Barry does. Barry does one kind thing on the way, so people root for him. His luck turns at
least twice. People end up baffled, never hurt. The last shot brings back a person, prop or line from the opening. No ending
that is only a pun, no fake endings, no jump scares, and never ask viewers to feel guilty or to comment.
Shots are linked by "but" and "so", never "and then". Something new to look at every line. No line only describes what the
picture already shows. Test every line: would a fourteen-year-old quote it to a friend? If not, sharpen it.

THE LINES
- One to four lines per shot, 2 to 11 words each. More than half of all lines are people talking to each other, short and
  in character. Conflict in every exchange: someone wants something and does not get it.
- Three to six times in the story nobody speaks and the picture does the joke: `who` is "action", `say` is empty and `seconds` is
  1.0 to 2.2. Use it for the biggest physical moment of a shot, right after the line that sets it up. Such a shot can hold
  spoken lines too. Silence before a calm short line makes it funnier.
- `who` is one of: narrator (Barry looking back, first person, dry British shopkeeper), barry (Barry speaking in the
  scene), kevin (keen, trusting, always slightly wrong), mia (sharp customer who notices everything), villain (smooth,
  smug), tiny (the villain's voice when he is small and squeaky), woman, man (townspeople), action (nobody speaks).
- When a line is said over one person's face, that person says it. If someone's size changed in an earlier shot, a line says
  so before it changes again.
- Plain spoken words a text-to-speech voice reads well: no digits, symbols, quotation marks, emojis or stage directions.
- Jokes work for people who have never played Roblox. Suitable for teens: no gore, weapons, romance, real people or
  brands. Do not resemble the earlier titles listed.

PICTURES. Each picture is an edit of one base picture: Barry in the road outside his shop on a sunny street.
- `picture` describes the frame BEFORE the action: who is there, what they wear, the place, the camera. At most three
  people matter. Full bodies except in close-ups, faces towards us, clear space above the heads for captions. Name each person's clothes and
  colours every time.
- Name the light in every `picture`, and change it as the story turns: golden morning, hard noon sun behind the rival, purple and
  orange sunset, blue night with warm windows, green northern lights. The light comes from behind or from the side.
- The light follows the feeling: warm while things are good, cold after the loss, warm again when Barry wins.
- Two colours per picture, one cool and one warm: blue rain and orange lanterns, violet dusk and a yellow doorway. At least a third
  of the story happens at night, in rain or just after it, with wet ground that mirrors the lamps, and once a huge moon.
- CLOSE-UPS: three to five shots, never two in a row, are one or two faces from the chest up, filling half the frame, with a strong
  printed feeling: the threat, the lie, the moment someone understands. Say "from the chest up" and leave the legs out. Never for a
  change of size.
- At least three real locations, and the action moves through them: over the roofs, down a cliff, along a pier.
- The rule acts through a prop or a body people can see in every scene, a bit further each time, and that same thing decides the end.
- THE WORLD NEVER ENDS. In every `picture`, name what is close (cobbles, puddles, flower boxes, crates), what is behind the people
  (three or four particular buildings, trees, stalls, townspeople busy with something) and what is far away (more roofs, hills, a
  clock tower, a bridge). Indoors: full shelves, a lamp, a window with the street behind it. Up in the sky: cloud banks, birds, the
  town and its fields below. The space for captions is a sky with clouds and light in it. Something small moves back there too.
- Go from tiny to enormous. Next to a close, calm face, cut to a view with real depth: rows of people to the horizon, a street
  seen from the clouds, someone the size of a tower. At least three shots are that big, each in its own place.
- Vary place, size and angle from shot to shot: street, inside the shop behind the counter, town square with a fountain and
  a crowd, a low camera looking up at a giant, road level beside someone's feet, inside something dark.
- The cast always looks the same. Barry: green bowler hat with a yellow band, big brown handlebar moustache, tall
  oval eyes, a big open mouth under the moustache, white shirt with full white sleeves, green apron with a small plain
  yellow badge, navy blue trousers. Kevin: bright yellow head and arms, plain blue torso, green legs, simple printed smile. Mia:
  long purple hair, pink jacket, blue trousers. A rival gets one strong silhouette and colour of his own. When Barry is
  not in the shot, say "The shopkeeper is gone" and say who stands there instead.
- Barry's printed face shows what he feels, and it is different from shot to shot. Name it in every `picture` he is in: big open
  grin, shouting with a wide mouth, gritted teeth in panic, jaw dropped, smug half smile. A clip may switch it once, at the
  moment something goes wrong. His mouth never moves with the words.
- Every face stays visible in every shot: hats sit above the eyes, and nobody is hidden by a prop unless that is the joke.
- A giant's whole head, hat included, sits between a quarter and a third of the way down, with empty sky above it. The app's
  buttons cover the top of the screen.
- `same_as`: the earlier shot whose picture this one is edited from, when a place or a new person must look the same. In a later
  part, a minus number means a shot of the part before it: -4 is its shot 4. Use it for everyone and every place that comes back.
MOVEMENT. This is what people watch again. Every clip is a burst, not a drift.
- Three beats: a tiny wind-up (he crouches, the ground trembles), a sudden burst, then a moment where everything settles.
- The world answers the action: a ring of dust, bouncing gravel, a rattling window, hats that hop, cloth that whips, a crowd that
  is blown back a step. Name one or two of these every time.
- Calm against chaos: whoever is most in control barely moves while everything around him goes mad.
- `camera`: hold (default; the only one for size changes and transformations that have to be read exactly), push_in (a calm or worried
  face), pull_back (the reveal of something huge), follow (someone flying, falling or sliding), orbit (a hero or rival stands
  still). At least four shots move the camera, and never the same way twice in a row. Do not describe the camera inside `clip`.
- One running gag of movement comes back three times, bigger each time.
- The rule has a POWER LOOK of its own, the same every time it strikes: one glow colour that fits it (say ice blue, gold or acid green),
  light that shines on the people and the ground around it, sparks or glowing cracks that race outwards. For that second the sky
  goes dark as if the sun was switched off, then the normal light is back. Small and quick at first, sky-wide at the climax.
- Freeze people in the middle of something: mid-run, mid-jump, an arm up. A pose with a story beats someone standing straight.
CLIPS. `clip` is one big physical change that reads with no sound: someone shrinks, grows, topples, is swallowed by a hat, a
crowd recoils. Say exactly what moves, how, and what stays still and the same size. For a change of size say "smoothly, all of
him evenly in proportion, feet flat on the ground in the same spot,
the face visible under the hat". Someone who shrinks ends as a complete tiny person, never as a hat. Never ask for talking,
finger gestures or writing.
- `must_show` is the one thing a viewer has to see for the lines to make sense.

A STORY THAT WORKED, lines only:
[Barry shrinks to Mia's knee] narrator: In this town, every lie makes you shorter. / narrator: And I'm a salesman.
[shop counter] mia: Is this bread fresh? / barry: Baked this morning! [he sinks behind the counter]
[a TV weatherman shrinks to nothing, only his umbrella is left] narrator: Our weatherman lied every single day. / narrator: Now we just have his umbrella.
[Kevin in a pink lampshade] kevin: Barry, does this hat suit me? / barry: You look like a bedroom lamp, Kevin. / narrator: The truth makes you taller. Just not popular.
[a man in a long black coat, taller than the houses] narrator: Then came the tallest man in town. / villain: I have never told a lie in my life. / villain: Friday. The shorter man gives up his shop.
[Kevin beside the hem of the coat, wooden poles under it] kevin: Barry, why do his feet go clack? / kevin: Poor man. Terrible shoes.
[town square] villain: Any last words, shopkeeper? / barry: Yes. I love Mondays. [he shrinks to a mouse] / villain: You lose!
[under the coat] barry: No. Now I fit. [he shoves a stilt]
[the giant topples] villain: Wait. Wait! Not the legs!
[a tiny man beside two stilts and an empty coat] narrator: He wasn't the tallest man in town. / narrator: He was the biggest liar. / tiny: I can explain!
[tiny Barry and Kevin] kevin: You're still tiny, Barry. / barry: Not for long. That hat is dreadful, Kevin. [he grows]
[Barry above the houses] mia: And my bread? / barry: Baked last March. [he grows into the clouds]
Match that density, that many reversals and that kind of ending. Never reuse its rule, rival, props or jokes."""

PUNCH_UP = """Here is the first draft of a story. Be the toughest comedy editor in the business, then return the whole story again,
better. Go through it line by line:
- Would the first two lines stop someone who is scrolling past? If another rule for the same idea is stronger, change it.
- Is every line needed, and is it the shortest, most surprising way to say it? Cut or replace the flat ones.
- Can a viewer who only sees the pictures follow the story? Is every clip one big, simple change?
- Would someone replay the biggest moment? If the movement is only a lean, a nod or a turn, make it a burst with consequences. Is
  there real scale, changing light, and a moment where the picture is funny without words?
- Is the clue planted early and fair? Does the rule itself beat the rival? Does the last word get the biggest laugh?
- Is there a mystery within fifteen seconds that a viewer needs solved? Does the last shot make waiting for the next part hurt, or,
  in the final part, does the answer surprise and still feel fair?
- Does each shot look clearly different from the one before it?
Keep to every limit in your instructions."""


class Line(BaseModel):
    who: Literal["narrator", "barry", "kevin", "mia", "villain", "tiny", "woman", "man", "action"]
    say: str = Field(description='the spoken words; empty when who is "action"')
    seconds: float = Field(0, description='only for "action": how long the picture plays with nobody speaking, 1.0 to 2.2')


class Shot(BaseModel):
    lines: list[Line] = Field(description="one to four lines, in order")
    picture: str
    clip: str
    camera: Literal["hold", "push_in", "pull_back", "follow", "orbit"] = "hold"
    must_show: str
    same_as: int = Field(0, description="number of the earlier shot this picture is edited from, 0 for the base picture, minus "
                                        "the shot number for a shot of the previous part")


class Story(BaseModel):
    title: str = Field(description='starts with "In THIS town," and states the rule or the danger of this part, under 60 characters, one emoji at most, no part number')
    description: str
    tags: list[str]
    parts: int = Field(2, description="how many parts the whole story has, 2 or 3; keep the number when continuing one")
    plan: str = Field("", description="for the writers only: the answer to the mystery, where it is planted, and what happens in each "
                      "part that is still to come")
    shots: list[Shot]


class Framing(BaseModel):
    zoom: float = Field(description="1 is the whole frame, up to 2.2")
    x: float = Field(description="centre of the crop, 0 left to 1 right")
    y: float = Field(description="centre of the crop, 0 top to 1 bottom")


class Cut(BaseModel):
    """How one line is shown: a stretch of the shot's clip and a framing."""
    use_from: float = Field(description="second of the clip where the picture for this line starts")
    use_to: float = Field(description="second where it ends; the change the line is about must be inside")
    zoom: float = Field(1.0, description="1 is the whole frame. 1.4 to 2.0 goes close on whoever speaks or reacts, for variety, "
                        "but only when the thing the line is about stays in the crop")
    x: float = Field(0.5, description="centre of the crop, 0 left to 1 right; only matters when zoom is above 1")
    y: float = Field(0.45, description="centre of the crop, 0 top to 1 bottom")
    more: list[Framing] = Field(default_factory=list, description="further framings the same line cuts to, evenly spread over it while "
                                "the clip runs on: none for a line under about 5 words, one for 5 to 9 words, two for longer. Each differs "
                                "clearly from the one before (the speaker's face, the exact thing being named, the whole scene) and "
                                "keeps the action in view while it happens. None at all for a quiet, tender line: let that picture stay")
    move: Literal["none", "push", "shake"] = Field("none", description="added in the edit. push: a slow zoom in, for a calm face or a "
                                                   "clip whose camera holds still. shake: a short jolt at the start of the stretch, "
                                                   "only when something lands or bursts right there")
    caption: Literal["top", "mid", "low"] = Field("top", description="where a two-line caption never covers a face or hat in "
                                                  "this framing: top is 17-28% down the frame you see, mid 42-53%, low 60-72%")


class ClipCheck(BaseModel):
    ok: bool
    problem: str = Field("", description="what a viewer would notice, with the time; empty if ok")
    redo: Literal["none", "clip", "picture"] = Field("none", description="clip: the first frame is fine and only the "
                                                     "movement went wrong; picture: the first frame itself is wrong")
    better_picture: str = Field("", description="full replacement picture description, only when redo is picture")
    better_clip: str = Field("", description="full replacement clip description, when redo is clip or picture")
    cuts: list[Cut] = Field(description="one per spoken line, in order: later lines use later stretches, and the change lands "
                            "while its line is said. Every cut to a new line changes the framing clearly")


class Fix(BaseModel):
    shot: int
    how: Literal["edit", "clip", "picture"] = Field(description="edit: the clip holds what is needed but the cut shows the "
                                                    "wrong part or crops it, free to change; clip or picture: it must be "
                                                    "made again, which costs money")
    cuts: list[Cut] = Field(default_factory=list, description="edit only: the full new list, one per spoken line of the shot")
    better_picture: str = ""
    better_clip: str = ""


class Fixes(BaseModel):
    fixes: list[Fix] = Field(description="only the shots that caused the hold, worst first, four at most")


def load_state() -> dict:
    if os.path.exists(STATE):
        return json.load(open(STATE))
    return {"current": None, "posted": [], "rejected": []}


def save_state(s: dict) -> None:
    json.dump(s, open(STATE, "w"), indent=1, ensure_ascii=False)
    json.dump(jobs(s), open(JOBS, "w"), indent=1, ensure_ascii=False)


def valid(st: Story, before: int = 0) -> str:
    """Why a draft can't be used, or an empty string. `before` is how many shots the previous part has."""
    if not 11 <= len(st.shots) <= 16:
        return f"{len(st.shots)} shots"
    if any(not 1 <= len(s.lines) <= 4 for s in st.shots):
        return "a shot needs one to four lines"
    silent = [x for s in st.shots for x in s.lines if x.who == "action"]
    if len(silent) > 10 or any(x.say.strip() or not 0.8 <= x.seconds <= 2.6 for x in silent):
        return "action lines are silent, 1.0 to 2.2 seconds, ten at most"
    if sum(s.camera != "hold" for s in st.shots) < 3:
        return "the camera moves in fewer than three shots"
    long = [i for i, s in enumerate(st.shots, 1) if any(x.who != "action" and not 1 <= len(x.say.split()) <= 15 for x in s.lines)]
    if long:
        return f"line length in shots {long}"
    words = sum(len(x.say.split()) for s in st.shots for x in s.lines)
    if not 150 <= words <= 250:
        return f"{words} spoken words"
    if not 2 <= st.parts <= 3 or not st.plan.strip():
        return "two or three parts, with a plan"
    if any(s.same_as < -before or s.same_as >= i for i, s in enumerate(st.shots, 1)):
        return "same_as points to a shot that does not exist"
    return ""


def write_story(cfg: dict, state: dict) -> dict | None:
    import anthropic
    client = anthropic.Anthropic()
    other = json.load(open(os.path.join(ROOT, "state", "roblox-stories.json")))
    seen = [p["title"] for p in state["posted"] + state["rejected"] + other["posted"][-60:]]
    model = cfg.get("writer_model", "claude-opus-5-5")
    ask = ("Think of eight town rules. For each, picture the first two seconds and the final twist. Pick the one a stranger "
           "would stop scrolling for and that has the cleverest ending, and write it. Earlier titles:\n" + ("\n".join(seen) or "(none)"))

    prev = state.get("series")        # the part before this one, when a story is still running
    part, before = (prev["part"] + 1, len(prev["shots"])) if prev else (1, 0)
    if prev:
        told = "\n".join(f"{n}. {spoken(x)}\n   picture: {x['picture']}\n   clip: {x['clip']}" for n, x in enumerate(prev["shots"], 1))
        ask = (f"Write part {part} of {prev['parts']} of this story{', the FINAL part' if part == prev['parts'] else ''}. It starts from the "
               "cliffhanger, and its first line catches up someone who never saw the part before, in one breath. Keep the rule, the cast and "
               "every fact. A new rival or a worse danger, new gags, bigger pictures than before.\n"
               f"THE PLAN\n{prev['plan']}\n\nPART {prev['part']}: {prev['title']}\n{told}\n\nEarlier titles:\n" + "\n".join(seen))

    elif state.get("ideas"):        # hand-picked ideas come first, one per story
        ask = f"Write part 1 of this story idea, in your own words and with your own jokes.\n{state['ideas'][0]}\n\nEarlier titles:\n" + "\n".join(seen)

    def draft(content: str) -> Story | None:
        # streamed: the SDK refuses a plain request this long ("Streaming is required ...")
        with client.messages.stream(model=model, max_tokens=24000, output_config={"effort": "high"}, system=cached_system(SYSTEM),
                                    output_format=Story, messages=[{"role": "user", "content": content}]) as stream:
            final = stream.get_final_message()
            log_usage(final, "skits.grok_story.draft")
            return final.parsed_output
    note = ""
    for _ in range(3):
        st = draft(ask + note)
        why = valid(st, before) if st else "no story returned"
        if not why:
            context = f"{ask}\n\n" if prev else "It is part 1.\n\n"
            better = draft(f"{context}{PUNCH_UP}\n\nEarlier titles:\n" + "\n".join(seen) + "\n\nDRAFT\n" + st.model_dump_json(indent=1))
            st = better if better and not valid(better, before) else st
            if not prev and state.get("ideas"):
                state["ideas"].pop(0)
            sid = dt.datetime.now(dt.timezone.utc).strftime("%y%m%d%H%M")
            shots = [{**s.model_dump(), "take": 1, "redo": "picture", "picture_post": "", "check": None} for s in st.shots]
            return {"id": sid, "status": "clips", "title": st.title, "description": st.description, "tags": st.tags,
                    "story": prev["story"] if prev else sid, "part": part, "parts": prev["parts"] if prev else st.parts, "plan": st.plan,
                    "before": [x["picture_post"] for x in prev["shots"]] if prev else [], "shots": shots, "redos": 0}
        print(f"draft not usable: {why}")
        note = f"\n\nYour last draft was not usable ({why}). Follow the limits exactly."
    return None


def spoken(shot: dict) -> str:
    return " / ".join(f"{x['who']}: {x['say']}" if x["say"] else f"(nobody speaks for {x['seconds']} s, the action plays)"
                      for x in shot["lines"])


def clip_key(story: dict, n: int) -> str:
    return f"barrygrok-{story['id']}-{n:02d}-t{story['shots'][n - 1]['take']}"


def full_title(cur: dict) -> str:
    return f"{cur['title']} (Part {cur['part']})" if cur.get("parts", 1) > 1 else cur["title"]


def jobs(state: dict) -> dict:
    """What the grok.com session still has to make, in order."""
    out, cur = [], state.get("current")
    if cur and cur["status"] == "clips":
        for n, s in enumerate(cur["shots"], 1):
            if s["check"]:
                continue
            j = {"shot": n, "save_as": clip_key(cur, n) + "-<picture post id>.mp4",
                 "clip_prompt": f"{s['clip'].strip()} {QUIET}{CAMERA[s.get('camera', 'hold')]}"}
            if s["redo"] == "clip" and s["picture_post"]:
                j["use_picture"] = s["picture_post"]
            else:
                src = s["same_as"]
                if src < 0:
                    j["edit_from"] = cur["before"][-src - 1] or BASE_PICTURE
                else:
                    j["edit_from"] = (cur["shots"][src - 1]["picture_post"] or f"the picture made for shot {src}") if src else BASE_PICTURE
                j["picture_prompt"] = f"{s['picture'].strip()} {STYLE}"
            out.append(j)
    return {"story": cur["id"] if cur else "", "title": full_title(cur) if cur else "", "jobs": out}


def find_clip(clips: str, story: dict, n: int) -> str:
    got = sorted(glob.glob(os.path.join(clips, clip_key(story, n) + "*.mp4")))
    return got[-1] if got else ""


def duration(path: str) -> float:
    r = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", path],
                       capture_output=True, text=True)
    return float(r.stdout.strip() or 0)


def _still(path: str, t: float, width: int = 432) -> dict:
    raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{t:.2f}", "-i", path, "-frames:v", "1", "-vf", f"scale={width}:-2",
                          "-f", "image2", "-c:v", "mjpeg", "-q:v", "3", "-"], capture_output=True, check=True).stdout
    return {"type": "image", "source": {"type": "base64", "media_type": "image/jpeg", "data": base64.b64encode(raw).decode()}}


def check_clip(cfg: dict, path: str, shot: dict) -> ClipCheck:
    """Claude looks at one clip before it goes in the cut, so a redo only costs that clip.
    Mochi 2026-12-30: free by default, see check_clip_code; this paid check only runs with VIDEO_REVIEW=ai."""
    from autoclip.code_qa import paid_review_on
    if not paid_review_on():
        return check_clip_code(path, shot)
    import anthropic
    d = duration(path)
    content = []
    for k in range(8):
        t = 0.05 + (d - 0.2) * k / 7
        content += [{"type": "text", "text": f"{t:.1f}s"}, _still(path, t)]
    content.append({"type": "text", "text": (
        f"Frames from a {d:.1f} s silent clip for an animated story. Said over it, in order: {spoken(shot)}\n"
        f"Picture asked for: {shot['picture']}\nAction asked for: {shot['clip']} "
        f"{CAMERA[shot.get('camera', 'hold')]}\nThe viewer must see: {shot['must_show']}\n"
        "Decide if it can go in a polished Short. It must be made again if: what the viewer must see is missing or "
        "unreadable; the wrong person is shown, or Barry (green bowler with yellow band, brown handlebar moustache, "
        "tall oval eyes, white sleeves, green apron, navy trousers) looks different or appears where he shouldn't; it doesn't look like a classic blocky Roblox avatar (box "
        "torso, solid block limbs, flat printed face); a body or object is broken, doubled, merged or melting; there is readable "
        "or garbled text; the place is an empty void, a bare flat plain or a blank backdrop instead of a full world; the big action is so weak or slow that it looks like a still picture. Faces are printed and never move when someone speaks: that is right, and Barry's expression may differ from shot to shot. Joints matter most (Mochi, 2026-12-30): reject limbs that bend like rubber, "
        "come off the shoulder or hip, pass through a body, or feet that skate. Do "
        "not reject for small imperfections nobody would notice at full speed, and first see whether shorter stretches avoid the "
        f"problem. Then plan the edit: exactly {len(shot['lines'])} cuts, one per line, in order (a stretch where nobody speaks is a line too: "
        "give it the burst itself). If it must be redone, write a "
        "simpler and more exact prompt than the one that failed.")})
    r = anthropic.Anthropic().messages.parse(
        model=cfg.get("review_model", "claude-opus-5-5"), max_tokens=4000, output_config={"effort": "medium"},
        messages=[{"role": "user", "content": content}], output_format=ClipCheck)
    log_usage(r, "skits.grok_story.check_clip")
    if r.parsed_output is None:
        raise RuntimeError("the clip check returned nothing")
    ck = r.parsed_output
    if ck.ok and len(ck.cuts) != len(shot["lines"]):
        raise RuntimeError(f"the clip check planned {len(ck.cuts)} cuts for {len(shot['lines'])} lines")
    return ck


def check_clip_code(path: str, shot: dict) -> ClipCheck:
    """The free clip check: is the file a usable clip (length, not black, not a still picture), then a plain edit plan,
    one even stretch of the clip per line at full frame. It can't see whether the clip shows what was asked for, and
    it plans no close-ups: the session that watches the story before it posts does that by eye, and can put its own
    cuts in the state file (shots[n].check.cuts)."""
    n = len(shot["lines"])
    try:
        d = duration(path)
        log = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", path, "-an", "-vf",
                              "blackdetect=d=0.5:pic_th=0.98:pix_th=0.08,freezedetect=n=-60dB:d=2", "-f", "null", "-"],
                             capture_output=True, text=True, timeout=300).stderr
    except Exception as e:  # noqa: BLE001
        return ClipCheck(ok=False, problem=f"the clip can't be read ({type(e).__name__})", redo="clip", better_clip=shot["clip"], cuts=[])
    black = sum(float(x) for x in re.findall(r"black_duration:\s*([\d.]+)", log))
    still = sum(float(x) for x in re.findall(r"freeze_duration:\s*([\d.]+)", log))
    problem = ""
    if d < max(2.0, 0.8 * n):
        problem = f"the clip is only {d:.1f} s long for {n} lines"
    elif black > 0.5 * d:
        problem = f"the clip is black for {black:.1f} of {d:.1f} s"
    elif still > 0.8 * d:
        problem = f"nothing moves in the clip ({still:.1f} of {d:.1f} s is a still picture)"
    if problem:
        return ClipCheck(ok=False, problem=problem, redo="clip", better_clip=shot["clip"], cuts=[])
    a, b = 0.05, max(0.3, d - 0.15)
    step = (b - a) / n
    return ClipCheck(ok=True, cuts=[Cut(use_from=round(a + k * step, 2), use_to=round(a + (k + 1) * step, 2), caption="low")
                                   for k in range(n)])


def ask_redo(cur: dict, n: int, redo: str, picture: str, clip: str, why: str) -> bool:
    """Queue shot n to be made again. False when the story has used up its redos."""
    s = cur["shots"][n - 1]
    if s["take"] > MAX_REDOS_PER_SHOT or cur["redos"] >= MAX_REDOS_PER_STORY:
        return False
    if redo == "picture" and picture.strip():
        s["picture"] = picture.strip()
    if clip.strip():
        s["clip"] = clip.strip()
    s.update(take=s["take"] + 1, redo=redo, check=None, why=why[:300])
    cur["redos"] += 1
    cur["status"] = "clips"
    return True


async def _say(text: str, voice: dict, path: str) -> list:
    """Speak one line. The free voice service drops a call now and then, so it gets five tries, the last two in a spare voice."""
    import edge_tts
    for k in range(5):
        name = voice["edge_voice"] if k < 3 else voice["spare"]
        words = []
        try:
            c = edge_tts.Communicate(text, name, rate=voice["edge_rate"], pitch=voice["edge_pitch"], boundary="WordBoundary")
            with open(path, "wb") as f:
                async for x in c.stream():
                    if x["type"] == "audio":
                        f.write(x["data"])
                    elif x["type"] == "WordBoundary":
                        words.append([x["offset"] / 1e7, x["duration"] / 1e7, x["text"]])
            if words:
                return words
        except Exception as e:  # noqa: BLE001
            print(f"voice {name}, try {k + 1}: {type(e).__name__}")
        await asyncio.sleep(3 * (k + 1))
    raise RuntimeError(f"no voice for: {text}")


def chunks(say: str, words: list, dur: float) -> list[tuple[float, float, str]]:
    """Captions of one to three words, timed to the voice. The last one stays until the shot ends."""
    norm = lambda x: re.sub(r"[^a-z0-9]", "", x.lower())  # noqa: E731
    toks, starts, k = say.split(), [], 0
    for tok in toks:                       # the voice drops punctuation and may split a token in two
        starts.append(words[min(k, len(words) - 1)][0])
        want, got = norm(tok), ""
        while k < len(words) and len(got) < len(want):
            got += norm(words[k][2])
            k += 1
    groups, cur = [], []
    for i, tok in enumerate(toks):
        cur.append(i)
        if len(cur) == 3 or re.search(r"[.,!?;:]$", tok) or len(" ".join(toks[j] for j in cur)) >= 15:
            groups.append(cur)
            cur = []
    if cur:
        groups.append(cur)
    for g, nxt in zip(groups, groups[1:]):     # "NOW HAS A" reads badly alone: small words lead the next caption
        while len(g) > 1 and toks[g[-1]].lower() in LEAD_IN:
            nxt.insert(0, g.pop())
    out = []
    for g, nxt in zip(groups, groups[1:] + [None]):
        out.append((starts[g[0]] if out else 0.0, starts[nxt[0]] if nxt else dur, " ".join(toks[j] for j in g).upper()))
    return out


def clauses(say: str, words: list, dur: float) -> list[tuple[float, float, str]]:
    """The line cut at its commas and full stops, timed to the voice, so the reviewer compares a frame with the words
    being said at that moment and not with something the line only says a second later. It widens each by 0.3 s."""
    out, first = [], 0.0
    parts = [p for p in re.split(r"(?<=[.,!?;:])\s+", say) if p]
    timed = chunks(say, words, dur)
    done = 0
    for p in parts:
        n = len(p.split())
        seen = 0
        for x, y, text in timed:
            seen += len(text.split())
            if seen == done + n:
                out.append((first, y, p))
                first = y
                break
        done += n
    return out


def caption(text: str, path: str, colour: tuple = (255, 255, 255)) -> None:
    from PIL import Image, ImageDraw, ImageFilter, ImageFont
    font = ImageFont.truetype(os.path.expanduser("~/.fonts/Montserrat-ExtraBold.ttf"), 84)
    lines = [""]
    for w in text.split():
        if lines[-1] and font.getlength(lines[-1] + " " + w) > 740:
            lines.append("")
        lines[-1] = (lines[-1] + " " + w).strip()
    im = Image.new("RGBA", (W, 300), (0, 0, 0, 0))
    y0 = 150 - 48 * (len(lines) - 1)
    for blur in (True, False):
        d = ImageDraw.Draw(im)
        for i, line in enumerate(lines):
            d.text((W // 2, y0 + 96 * i), line, font=font, anchor="mm", fill=(0, 0, 0, 170) if blur else (*colour, 255),
                   stroke_width=14 if blur else 8, stroke_fill=(0, 0, 0, 170 if blur else 255))
        if blur:
            im = im.filter(ImageFilter.GaussianBlur(9))
    im.save(path)


def line_timing(voice_end: float, c: dict, clip_len: float, last: bool) -> tuple[float, float, float, float]:
    """(start in the clip, stretch used, speed, seconds on screen). The change always finishes before the cut."""
    b = min(clip_len - 0.05, c["use_to"])
    a = max(0.0, min(c["use_from"], b - 0.3))
    dur = voice_end + c.get("hold", 0.9 if last else 0.12)
    speed = min(MAX_SPEED, max(MIN_SPEED, (b - a) / dur))
    if (b - a) / speed > dur + 0.05:        # too long even at top speed: keep the end, where the change lands
        a = b - dur * speed
    b = min(clip_len - 0.05, max(b, a + dur * speed))
    return a, b - a, speed, dur


def moving(c: dict, dur: float) -> str:
    """The edit's own camera: a slow push in, or a jolt that dies out in half a second."""
    if c.get("move") == "push":
        n = max(1, round(dur * FPS))
        return (f",scale={2 * W}:{2 * H},zoompan=z='1+0.09*min(1\\,on/{n})':x='iw/2-iw/zoom/2':y='ih*0.42-ih*0.42/zoom':d=1:"
                f"s={W}x{H}:fps={FPS},setsar=1")
    if c.get("move") == "shake":
        w, h = round(W * 1.05 / 2) * 2, round(H * 1.05 / 2) * 2
        return (f",scale={w}:{h},crop={W}:{H}:x='(iw-ow)/2*(1+0.9*exp(-7*t)*sin(70*t))':y='(ih-oh)/2*(1+0.9*exp(-7*t)*cos(83*t))'"
                ",setsar=1")
    return ""


def bed(total: float, starts: list[float], path: str) -> None:
    """Our own light, sneaky music plus a soft whoosh on every new shot. No samples, nothing to license."""
    import wave

    import numpy as np
    sr = 48000
    mix, rng = np.zeros(int(sr * (total + 2))), np.random.default_rng(7)

    def add(t: float, x) -> None:
        i = int(t * sr)
        mix[i:i + x.size] += x[: max(0, mix.size - i)]

    def pluck(midi: int, dur: float, gain: float):
        t = np.arange(int(sr * dur)) / sr
        f = 440 * 2 ** ((midi - 69) / 12)
        tone = np.sin(2 * np.pi * f * t) + 0.45 * np.sin(4 * np.pi * f * t) + 0.18 * np.sin(6 * np.pi * f * t)
        return tone * np.exp(-t * 11) * np.minimum(1, t / 0.004) * gain
    beat = 60 / 116 / 2
    bass = [45, None, 52, None, 45, None, 51, 52, 43, None, 50, None, 41, None, 40, None]      # tiptoe bass in A minor
    top = [None, 69, None, 72, None, 71, 69, None, None, 67, None, 71, None, 69, 68, None]
    for k in range(int(total / beat) + 1):
        for note, gain, dur in ((bass[k % 16], 0.55, 0.45), (top[k % 16], 0.20, 0.3)):
            if note:
                add(k * beat, pluck(note, dur, gain))
        if k % 2:
            n = int(0.03 * sr)
            add(k * beat, np.diff(rng.standard_normal(n + 1)) * np.exp(-np.arange(n) / sr * 160) * 0.05)
    mix *= 0.09 / (np.abs(mix).max() + 1e-9)
    for t in starts[1:]:
        n = int(0.26 * sr)
        x = np.convolve(rng.standard_normal(n), np.ones(10) / 10, mode="same") * np.sin(np.pi * np.linspace(0, 1, n)) ** 2
        add(max(0.0, t - 0.12), x * 0.12)
    mix = mix[: int(sr * total)]
    mix[-int(0.5 * sr):] *= np.linspace(1, 0, int(0.5 * sr))
    with wave.open(path, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(sr)
        w.writeframes((np.clip(mix, -1, 1) * 32767).astype("<i2").tobytes())


def cut(cfg: dict, cur: dict, clips: str, out: str) -> list[dict]:
    """Cut the story: every line gets its own stretch, framing, voice and caption colour, over music and ducked clip sound."""
    from autoclip import pronounce
    work = tempfile.mkdtemp(prefix="grokstory-")
    args, fc, caps, script, starts, t, i = [], [], [], [], [], 0.0, 0
    moods, hits = [], []            # a story with `music` on its shots gets a score that follows them
    rows = [(n, s, k) for n, s in enumerate(cur["shots"], 1) for k in range(len(s["lines"]))]
    wide = f"scale={W}:{H}:force_original_aspect_ratio=increase:flags=lanczos,crop={W}:{H},unsharp=5:5:0.5,setsar=1"
    for i, (n, s, k) in enumerate(rows):
        line, c, mp3, src = s["lines"][k], s["check"]["cuts"][k], f"{work}/n{i}.mp3", find_clip(clips, cur, n)
        voice, silent = VOICES.get(line["who"]), not line["say"].strip()
        words = [] if silent else asyncio.run(_say(pronounce.respell(line["say"]), voice, mp3))
        a, used, speed, dur = line_timing(line["seconds"] if silent else words[-1][0] + words[-1][1], c, duration(src), i == len(rows) - 1)
        dur = round(dur * FPS) / FPS
        if k == 0:
            starts.append(t)
        if s.get("music"):
            moods.append((t, s["music"] if isinstance(s["music"], str) else s["music"][k]))
        if c.get("hit") is not None:       # the big moment, in the clip's own time
            hits.append(t + max(0.0, c["hit"] - a) / speed)
        args += ["-i", src, *(["-f", "lavfi", "-t", f"{dur:.4f}", "-i", "anullsrc=r=48000:cl=mono"] if silent else ["-i", mp3])]
        v, m, z = 2 * i, 2 * i + 1, max(1.0, min(2.2, c.get("zoom", 1.0)))
        frames = [(z, c.get("x", 0.5), c.get("y", 0.45))]
        frames += [(max(1.0, min(2.2, m2["zoom"])), m2["x"], m2["y"]) for m2 in c.get("more") or []][:max(0, int(dur / 0.9) - 1)]
        crops = [f"crop=iw/{q:.3f}:ih/{q:.3f}:clip(iw*{x:.3f}-ow/2\\,0\\,iw-ow):clip(ih*{y:.3f}-oh/2\\,0\\,ih-oh)," if q > 1.01 else ""
                 for q, x, y in frames]
        marks = [round(dur * FPS * q / len(frames)) for q in range(len(frames) + 1)]
        fc.append(f"[{v}:v]trim={a:.3f}:{a + used:.3f},setpts=(PTS-STARTPTS)/{speed:.4f},fps={FPS},"
                  f"tpad=stop_mode=clone:stop_duration=6,trim=0:{dur:.4f},setpts=PTS-STARTPTS"
                  + (f",{crops[0]}{wide}{moving(c, dur)}[v{i}]" if len(frames) == 1 else
                     f",split={len(frames)}" + "".join(f"[s{i}_{q}]" for q in range(len(frames)))))
        if len(frames) > 1:
            for q, cr in enumerate(crops):
                fc.append(f"[s{i}_{q}]trim=start_frame={marks[q]}:end_frame={marks[q + 1]},setpts=PTS-STARTPTS,{cr}{wide}"
                          f"{moving(c, (marks[q + 1] - marks[q]) / FPS) if q == 0 else ''}[p{i}_{q}]")
            fc.append("".join(f"[p{i}_{q}]" for q in range(len(frames))) + f"concat=n={len(frames)}[v{i}]")
        fc.append(f"[{v}:a]atrim={a:.3f}:{a + used:.3f},asetpts=PTS-STARTPTS,atempo={speed:.4f},aresample=48000,volume={(0.9 if s.get('music') else 1.3) if silent else 0.5},"
                  f"afade=t=out:st={max(0.0, dur - 0.08):.3f}:d=0.08,apad,atrim=0:{dur:.4f},asetpts=PTS-STARTPTS[fx{i}]")
        fc.append(f"[{m}:a]aresample=48000,volume=1.6,apad,atrim=0:{dur:.4f},asetpts=PTS-STARTPTS[n{i}]")
        for j, (x, y, text) in enumerate([] if silent else chunks(line["say"], words, dur)):
            p = f"{work}/c{i}-{j}.png"
            caption(text, p, voice["colour"])
            caps.append((p, t + x, t + y, CAP_Y[c.get("caption", "top")]))
        for x, y, text in [] if silent else clauses(line["say"], words, dur):        # a one-word clause keeps a sliver around its middle
            script.append(dict(t0=t + min(x + 0.3, (x + y) / 2 - 0.05), t1=t + max(y - 0.31, (x + y) / 2 + 0.05), text=text, who=line["who"]))
        t += dur
    total = len(rows)
    if moods:
        from skits.story_score import score
        score(t, moods, starts, hits, f"{work}/bed.wav")
    else:
        bed(t, starts, f"{work}/bed.wav")
    args += ["-i", f"{work}/bed.wav"]
    fc.append("".join(f"[v{i}]" for i in range(total)) + f"concat=n={total}[v]")
    fc.append("".join(f"[fx{i}]" for i in range(total)) + f"concat=n={total}:v=0:a=1[fxc]")
    fc.append(f"[fxc][{2 * total}:a]amix=2:normalize=0[fx]")
    fc.append("".join(f"[n{i}]" for i in range(total)) + f"concat=n={total}:v=0:a=1,asplit[n][nk]")
    fc.append("[fx][nk]sidechaincompress=threshold=0.04:ratio=4:attack=15:release=250[fxd]")
    fc.append("[n][fxd]amix=2:normalize=0,loudnorm=I=-14:TP=-1.5:LRA=9,aresample=48000[a]")
    last = "v"
    for c, (p, x, y, cy) in enumerate(caps):
        args += ["-i", p]
        fc.append(f"[{last}][{2 * total + 1 + c}:v]overlay=0:{cy - 150}:enable='gte(t,{x:.3f})*lt(t,{y:.3f})'[o{c}]")
        last = f"o{c}"
    graph = f"{work}/graph.txt"
    open(graph, "w").write(";\n".join(fc))
    subprocess.run(["ffmpeg", "-v", "error", "-y", *args, "-filter_complex_script", graph, "-map", f"[{last}]", "-map", "[a]",
                    "-c:v", "libx264", "-crf", "19", "-maxrate", "6500k", "-bufsize", "13000k", "-preset", "medium", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k",
                    "-movflags", "+faststart", out], check=True)
    return script


def review_cut(path: str, script: list[dict], cur: dict) -> tuple[float, str]:
    """Median of three reviews, with the same fatal rules as the other stories."""
    import statistics
    from autoclip.visual_qa import review, review_rounds
    ctx = ("'In this town...' comedy story in the look of a real Roblox game: classic blocky avatars with solid block limbs and flat "
           "printed faces that never move, also when they speak. The caption colour shows who speaks: white is the narrator, "
           "who is Barry himself (green bowler with a yellow band, brown handlebar moustache, green apron; his printed expression changes "
           "from shot to shot on purpose), green is Barry "
           "speaking, yellow is Kevin (yellow head, blue torso), pink is Mia (purple hair, pink jacket), red is the rival, light "
           "blue is someone else in town. A line may play over the person being spoken to or about. Size changes are the story. Some moments have no words on purpose: the action plays, "
           "and the camera may move or jolt.")
    if cur.get("parts", 1) > 1:
        ctx += (f" This is part {cur['part']} of {cur['parts']} of one story"
                + (". It ends on a cliffhanger on purpose." if cur["part"] < cur["parts"] else ", the last one."))
    runs = review_rounds(lambda: review(path, kind="Roblox-style 3D comedy story Short with captions", context=ctx,
                                        script=script, frames=28, fatal=True)[1], 3)
    med = statistics.median(s for s, _ in runs)
    if sum("FATAL:" in r for _, r in runs) >= 2:
        med = min(med, 3)
    return med, f"median {med}/10 over {[s for s, _ in runs]}\n" + "\n".join(r for _, r in runs)


def fixes_for(cfg: dict, cur: dict, clips: str, report: str) -> list[Fix]:
    """Turn a failed review into fixes, looking at the clips: a better cut first, a new clip only if it must be."""
    import anthropic
    content = []
    for n, s in enumerate(cur["shots"], 1):
        path = find_clip(clips, cur, n)
        content.append({"type": "text", "text": f"SHOT {n}: {spoken(s)}\ncurrent cuts: {json.dumps(s['check']['cuts'])}\npicture: "
                        f"{s['picture']}\nclip: {s['clip']}\nframes at 0.1, 1.5, 2.9, 4.3 and 5.7 s:"})
        content += [_still(path, t, 240) for t in (0.1, 1.5, 2.9, 4.3, 5.7)]
    content.append({"type": "text", "text": "Reviewers held this Short. Find the shots that caused it and fix each in the "
                    "cheapest way that really solves it. If its clip already shows the action, change the cut (start later "
                    "so the action lands while the line is said, another framing, captions elsewhere), and give all its cuts. Ask for a new clip or "
                    "picture only when the frames show the action is missing or wrong, with a full, simple, exact prompt. "
                    "Leave out shots whose only complaints are matters of taste.\n\nREVIEWS\n" + report})
    r = anthropic.Anthropic().messages.parse(
        model=cfg.get("review_model", "claude-opus-5-5"), max_tokens=6000, output_config={"effort": "medium"},
        messages=[{"role": "user", "content": content}], output_format=Fixes)
    log_usage(r, "skits.grok_story.fixes_for")
    return [f for f in (r.parsed_output.fixes if r.parsed_output else []) if 1 <= f.shot <= len(cur["shots"])][:4]


def advance(cfg: dict, state: dict, clips: str) -> None:
    """Move the current story on until it needs Grok, or is ready to post."""
    if not state["current"] and state.get("next"):
        state["current"] = state["next"].pop(0)        # a story a session made by hand waits here until the current one is posted
        print(f"next up: {state['current']['title']}")
        return
    if not state["current"]:
        state["current"] = write_story(cfg, state)
        if state["current"]:
            print(f"wrote {state['current']['title']}")
        return
    cur = state["current"]
    if cur["status"] != "clips":
        return
    for n, s in enumerate(cur["shots"], 1):
        path = "" if s["check"] else find_clip(clips, cur, n)
        if not path:
            continue
        m = re.search(r"-t\d+-([0-9a-f-]{36})\.mp4$", path)
        s["picture_post"] = m.group(1) if m else s["picture_post"]
        ck = check_clip(cfg, path, s)
        print(f"shot {n} take {s['take']}: {'ok' if ck.ok else 'redo ' + ck.redo + ': ' + ck.problem}")
        if ck.ok:
            s["check"] = ck.model_dump(include={"cuts"})
        elif not ask_redo(cur, n, "clip" if ck.redo == "none" else ck.redo, ck.better_picture, ck.better_clip, ck.problem):
            cur["status"], s["why"] = "stuck", ck.problem[:300]      # out of redos: a Grok session decides, eleven clips aren't thrown away
            print(f"::warning title=Grok story stuck::shot {n} kept failing: {ck.problem[:400]}")
            return
        save_state(state)
    left = [n for n, s in enumerate(cur["shots"], 1) if not s["check"]]
    if left:
        print(f"waiting for Grok: shots {left}")
        return
    out = os.path.join(clips, f"ready-{cur['id']}.mp4")
    for _ in range(MAX_CUTS):
        script = cut(cfg, cur, clips, out)
        med, report = review_cut(out, script, cur)
        cur["qa"] = report[:3000]
        print(f"QA reviewer: {report}")
        if med >= float(cfg.get("skit_pass_median", 8)):
            cur["status"], cur["watched"] = "ready", False
            return
        os.replace(out, os.path.join(clips, f"held-{cur['id']}.mp4"))
        if not paid_review_on():      # a code-check fail is technical (sound, black frames, length): a new cut plan won't fix it
            cur["status"], cur["why"] = "stuck", report[:300]
            print(f"::warning title=Grok story held by the code check::{report[:400]}")
            return
        fixes = fixes_for(cfg, cur, clips, report)
        for f in fixes:
            print(f"fix shot {f.shot}: {f.how} {[c.model_dump() for c in f.cuts]} {f.better_clip}")
        edits = [f for f in fixes if f.how == "edit" and len(f.cuts) == len(cur["shots"][f.shot - 1]["lines"])]
        for f in edits:
            cur["shots"][f.shot - 1]["check"] = f.model_dump(include={"cuts"})
        remade = [ask_redo(cur, f.shot, f.how, f.better_picture, f.better_clip, "final review") for f in fixes if f.how != "edit"]
        if any(remade):
            return
        if not edits:
            break
    cur["status"] = "stuck"        # free cuts didn't settle it: the next Grok session looks at it


def post(cfg: dict, state: dict, clips: str) -> None:
    from autoclip import youtube
    from autoclip.outro import description_block, maybe_append
    cur, yt = state["current"], cfg["youtube"]
    video = maybe_append(os.path.join(clips, f"ready-{cur['id']}.mp4"), cfg)
    earlier = [p for p in state["posted"] if cur.get("part", 1) > 1 and p.get("story") == cur["story"]]
    links = "".join(f"\nPart {p['part']}: https://youtube.com/shorts/{p['youtube_id']}" for p in earlier)
    desc = (cur["description"].strip() + ("\n" + links if links else "") + "\n\nMade by Spawn Point. Not affiliated with Roblox Corporation.\n"
            "#Roblox #RobloxStory #Shorts" + description_block(cfg))
    tags = list(dict.fromkeys(cur["tags"] + ["roblox story", "in this town", "roblox animation"] + yt["base_tags"]))
    vid = youtube.upload(video, f"{full_title(cur)} #roblox #shorts"[:100], desc, tags, yt, synthetic_label=False)
    state["posted"].append({"id": cur["id"], "title": full_title(cur), "youtube_id": vid, "style": "grok",
                            "posted_at": dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")})
    if cur.get("parts", 1) > 1:        # a one-off story in between doesn't end a running one
        state["series"] = None
        state["posted"][-1].update(story=cur.get("story", cur["id"]), part=cur["part"])
        if cur["part"] < cur["parts"]:
            state["series"] = {k: cur[k] for k in ("title", "part", "parts", "plan")} | {"story": cur.get("story", cur["id"]), "shots": [
                {k: x[k] for k in ("lines", "picture", "clip", "picture_post")} for x in cur["shots"]]}
    state["current"] = None
    print(f"uploaded https://youtube.com/shorts/{vid}")


def reviewer_awake(cfg: dict) -> None:
    """Raises when the Claude API can't answer, for example without credit."""
    if not paid_review_on():
        return                     # the code gate needs no credit
    import anthropic
    anthropic.Anthropic().messages.create(model=cfg.get("review_model", "claude-opus-5-5"), max_tokens=16,
                                          messages=[{"role": "user", "content": "Say ok."}])


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("clips")
    ap.add_argument("--dry-run", action="store_true", help="never upload")
    ap.add_argument("--watched", default="", help="id of the finished story whose frames a session has looked at: it may post")
    ap.add_argument("--config", default="config.roblox.yaml")
    a = ap.parse_args()
    cfg = yaml.safe_load(open(os.path.join(ROOT, a.config)))
    state = load_state()
    try:
        cur = state["current"]
        if cur and cur["status"] == "clips" and not a.dry_run and all(s["check"] for s in cur["shots"]):
            reviewer_awake(cfg)      # a cut takes 7 minutes and 80 MB: don't rebuild it every half hour for a reviewer without credit
        advance(cfg, state, a.clips)
        cur = state["current"]
        if cur and cur["status"] == "ready" and a.watched == cur["id"]:
            cur["watched"] = True
        if cur and cur["status"] == "ready" and not cur.get("watched"):
            print(f"{cur['id']} is cut and reviewed; it posts once a session has watched it (input watched)")
        elif cur and cur["status"] == "ready" and not a.dry_run and cfg.get("grok_story_post", False):
            from scripts import rotation
            ok, why = rotation.decide("grok")
            print(f"rotation: {why}")
            if ok:
                post(cfg, state, a.clips)
    except Exception as e:  # noqa: BLE001 - the next timer run tries again; Mochi wants no failure emails
        traceback.print_exc()
        print(f"::warning title=Grok story step failed::{type(e).__name__}: {str(e)[:500]}")
    finally:
        save_state(state)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
