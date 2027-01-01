# Barry's Grok stories: what one session does

Goal: 4-6 finished stories a week from Grok's weekly limit (Mochi, 2026-12-23). A clean story uses about 10% of the
week, one with 6 redos about 15%. (12 shots in the Roblox look took about 12% on 2026-12-24, no redos needed.) Never buy credits, top-ups or a bigger plan.

The look is a real Roblox game (Mochi, 2026-12-24): classic blocky avatars, one solid block per limb, flat printed faces.
Barry has the "talking face" Mochi picked on 2026-12-24 (base picture `593fa6ab-9db7-4d06-901e-e7917cd93e4f`): tall oval eyes, a
big open mouth, white sleeves, green apron with a small yellow badge, navy trousers. His expression changes from shot to shot.
Reject any picture with bare tan arms or green trousers on him, or where people look like smooth toys. Every shot carries one to four lines, each with
its own voice. A line with `who: action` is silent: the picture plays alone for that many seconds.

Movement is what makes people watch again (Mochi, 2026-12-27, after the 818K-view "You missed. Give it a second" Short): a calm
face against huge chaos, one short wind-up, a sudden burst, then dust and cloth settling; light that changes from shot to shot
(golden morning, sun behind the rival, purple sunset, blue dusk); views with real depth; a camera that sometimes moves. Remake
a clip whose big action comes out as a small lean or a drift. The picture must already have the light and the depth, because the
clip only moves what is in it. Take the ideas only, never that video's characters, jokes or shots.

Stories come in two or three parts (Mochi, 2026-12-27: longer, more hooking, told in parts). Each part beats its own rival and
ends on a cliffhanger; the last one solves the mystery. `current.plan` in the state holds the answer. The next part is written
by itself once the part before it is posted, and `edit_from` can then point to a picture from that earlier part.

`barry-grok.yml` writes the story, checks each clip, cuts, reviews and posts. A session only makes what
`state/grok-jobs.json` on `main` lists. The rest happens by itself.

## Before opening the browser
1. Read `state/grok-jobs.json` and `state/grok-stories.json` on `main`. No jobs: stop, there is nothing to make.
2. Use only the clipping VM's Brave: Claude in Chrome device `91e9a14a-34f5-4ab0-a40b-eaaca74f4f80`. Never the gaming PC.
   If it isn't connected, stop.
3. Open `https://grok.com/?_s=usage`. At 85% or more of the week used, close the tab and stop until the reset
   (Tuesdays 2:51 PM Pacific).
4. If pages take minutes to load, Roblox Studio is probably open on the VM and using the CPU.

## Pictures
Open `https://grok.com/imagine/post/<edit_from>?scope=asset` and wait about 20 s. Click the edit box, pick image mode
(first icon), put in `picture_prompt`, send, wait about 23 s. The new id is the last part of the page address.
Look at every picture before making a clip from it. Fix these first, because pictures are cheap:
- the wrong person, a second Barry, claw hands, text on signs
- no empty space where the thing will land and grow: put the person on the left and ask for empty road on the right
- the object isn't clearly visible, or is hidden behind the person

## Clips
On the picture's page: click the edit box, pick video mode (second icon), set 720p and 6s, put in `clip_prompt`,
send, wait about 37 s. Never use the word "balloon" for something growing.

Put text in with JavaScript. Typing long text freezes the tab:

```js
const e=[...document.querySelectorAll('[contenteditable=true]')].pop(); e.focus();
document.execCommand('selectAll'); document.execCommand('insertText',false,TEXT)
```

Work in two or three tabs at once: one makes a picture while another makes a clip. With four, Brave puts tabs to sleep. If a
picture never appears and the box shows an old prompt, reload the page and send again.

Download each clip from its own page. The browser silently blocks a second download without a real click, so put a link on
the page and click it with the mouse, then check that the file arrives on `grok/clips` before leaving the page. The name must be `save_as` with the picture's id filled in:

```js
const id=location.pathname.split('/').pop();
const r=await fetch('https://assets.grok.com/users/a7801b5c-8c0f-42b0-b331-a3e8cd37f54c/generated/'+id+'/generated_video.mp4',{credentials:'include'});
if(!r.ok) throw new Error('not ready '+r.status);
const a=document.createElement('a'); a.href=URL.createObjectURL(await r.blob()); a.download=NAME; a.textContent='SAVE';
a.style='position:fixed;left:0;top:0;width:400px;height:200px;z-index:99999;background:#fc0'; document.body.appendChild(a)   // then click it
```

Check arrivals with `gh api "repos/mochimosh101/leonida-clips/contents?ref=grok/clips"` a minute or two after the save. A plain
`git fetch origin grok/clips` can leave the local copy of that branch old. Never save a clip twice: each save restarts the
3-minute wait below.

Look at every clip before downloading it. On the clip's page, draw six frames of it across the top, then take a screenshot:

```js
const v=document.createElement('video'); v.muted=true; v.src=URL.createObjectURL(BLOB); await new Promise(k=>v.onloadeddata=k);
const c=document.createElement('canvas'); c.width=1200; c.height=356; c.style.cssText='position:fixed;left:0;top:0;z-index:99999';
for(let i=0;i<6;i++){v.currentTime=.2+i*1.05; await new Promise(k=>v.onseeked=k); c.getContext('2d').drawImage(v,i*200,0,200,356)}
document.body.appendChild(c)
```

When someone grows, Grok likes to add shoes, pockets or gloves. Say "simply gets bigger, like a picture being enlarged, nothing is
added", and name what stays bare or plain. A small white heap on a dry road doesn't read as snow: cover the whole street.

What the reviewer cares about most: Barry's head away from the edges, the drop itself on screen while the line says it, and
the same shop design and street from shot to shot. Things that grow need "its bottom edge stays flat on the road the whole
time", or they float up. Never press Escape on a post page: it leaves the page.

The VM pushes the files to the branch `grok/clips` and starts `barry-grok.yml` about 3 minutes after the last one.

### Joints come first (Mochi, 2026-12-30: "make sure rigging is top priority")
Six frames are not enough to judge movement. For every clip with a person moving, look at a second strip of 12 frames taken 0.12 s apart
across the fastest second. Make the clip again when an arm or leg bends like rubber, leaves its shoulder or hip, or passes through
a body; when somebody acts with one arm or the head while the rest of the body is frozen; when a hand grows fingers or doesn't touch what it holds; when a head floats; or when feet skate while someone walks. If a second
take fails too, ask for a simpler move (a hop or one straight arm going up) or cut away before it goes wrong.

## After the clips
1. Look at the frames of every clip yourself (`grok/clips`, a few frames each). Read the workflow log.
2. Make the redos it lists. A shot gets 2 redos and a story 10. If a redo prompt is vague, write a better one.
3. A held cut is re-edited for free up to 3 times. If the story's status is "stuck" (free edits or redos ran out), look at `held-<id>.mp4` and the log: the
   `check.cuts` of a shot in `state/grok-stories.json` set the stretch, framing and caption place of each line. Then set the
   status back to "clips" and run the workflow.
4. Watch the finished `ready-<id>.mp4`. It never posts before you have: when it is good, run the workflow with
   `-f 'inputs[watched]=<id>'`, and it posts on the next story turn. Until then the regular story keeps the slot.
5. Set the clip length back to 10s, close every tab opened, and stop.

## Music that follows the scenes

Give each shot in `state/grok-stories.json` a `music` word, or a list with one word per line: `town`, `sneak`, `calm`, `dread`, `boss`,
`phase2`, `silence` (a hard stop) or `drain` (the power going out). Add `hit` to a cut, in the clip's own seconds, for a boom on the
big moment. Stories without `music` keep the quiet tiptoe loop. Code: `skits/story_score.py`, all synthesized, nothing to license.
