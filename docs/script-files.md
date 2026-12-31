# Script files: writing Shorts scripts without the paid API

Each block below is a complete brief for a writer who can't see this repo. The writer returns one JSON file per kind.
Check and queue it with `python scripts/queue_scripts.py file.json [--write]`. It refuses bad entries and never calls the API.
As long as a queue is not empty, the pipeline does not pay for writing.

## Tips series

```
Write one GTA 6 tips series for YouTube Shorts. One tip becomes one Short, two go out a day, so I need one series of 10 tips every 5 days.

RESEARCH: GTA 6 is out. Search the web and use only tips you found on a real page (guides, news). GTA 6 only, not GTA 5 or Online. No story spoilers, no glitches or exploits, nothing sexual. If two pages disagree, leave the tip out or word it so both are true.
VOICE: Rico Neon, a washed-up getaway driver. Deadpan, a bit smug, actually helpful. Plain words, no greeting, no channel name.
WHAT WORKS: number titles, cars, escaping the cops, and real names of cars, places and people. Best tip first.
ALREADY DONE, don't repeat: banking cash, masks, changing clothes, splitting up Jason and Lucia, scanning cars, trackers, auto-drive, leaving the engine running, Focus mode, shipwreck dives, jewelry stores, demolition derby, suppressors, weapon lockers, trunk outfits, Scooter Bros repairs, best early cars, car mistakes (GoPostal vans, impound, Moses' garage, gas station repairs, keyless cars, fuel).

Give me one JSON file, exactly in this shape:
{"kind": "tips", "series_title": "...", "item_word": "Tip", "topic": "...", "title_style": "count", "tips": [{"caption": "...", "narration": "...", "footage": "...", "source_url": "https://..."}]}

LIMITS
- series_title: 40 characters at most, contains GTA 6 and the number of tips, for example "10 Car Mistakes to Avoid in GTA 6"
- item_word: how each one is counted: Tip, Mistake, Trick, Car...
- tips: exactly as many as the title says, 10 at most
- caption: 5 to 12 words, sentence case, no emoji
- narration: 1 or 2 short sentences, a third very short one is fine, 30 words at most in total
- footage: the gameplay that would fit, a few words
- source_url: the page the tip came from
- never use: insane, mind-blowing, next level, game changer, unbelievable, subscribe
```

## Leonida Facts

```
Write 25 GTA 6 facts for YouTube Shorts. That is about one week.

RESEARCH: GTA 6 is out. Search the web and use only facts you found on a real page: hidden details, easter eggs, wildlife, NPCs, physics, records, how it was made. No story spoilers, no glitches or exploits, nothing sexual. Don't repeat any fact you already gave me.
VOICE: a real player telling a friend something they just found out. Contractions, short and long sentences mixed, one small opinion. Start every hook differently. Say numbers like a person would. End on a natural thought or a casual question.

Give me one JSON file, exactly in this shape:
{"kind": "facts", "facts": [{"hook": "...", "narration": "...", "title": "...", "banner": "...", "footage": "...", "source_url": "https://..."}]}

LIMITS
- hook: 12 words at most, never starts with "Did you know"
- narration: 45 to 70 words
- title: 70 characters at most, contains GTA 6
- banner: 28 characters at most
- footage: open-world gameplay that would fit, a few words
- source_url: the page the fact came from
- no greeting, channel name, emoji, hashtags or "subscribe"
- never use: insane, mind-blowing, crazy detail, next level, game changer, unbelievable, little-known, secret detail, here's the thing, buckle up, let that sink in, level of detail
```

## Sonia

```
Escribe 8 episodios para "Sonia ¿Y si...?", un canal de YouTube Shorts en español latino neutro.

SONIA: presentadora creada con IA, ingeniosa, curiosa, cálida, un poco teatral. Tutea. Solo dice dos frases: el hook y el final. Lo demás es texto en pantalla sobre imágenes. Video de 18 a 26 segundos.
IDEA: una premisa absurda pero fascinante, tres golpes que suben cada vez más, y un dato REAL que la sostiene. Busca cada dato en una página fiable. Si dudas de una cifra, no la uses.
LO QUE FUNCIONA: la mitad de los hooks son una pregunta directa (H1). Un tercio de los finales promete la parte 2 (E2). Casi nunca E3.
NO: "hola", el nombre del canal, consejos de dinero, salud o leyes, política, nada sexual ni gore, emojis.
YA USADO, no repetir ni parecido: Tierra al revés, asteroide de los dinosaurios, relojes, escuchar el Sol, parpadear, pulpos, perros domesticados, internet apagado, espejos, océanos dulces, anillos de Saturno, cola humana, día más largo que un año, hormigas gigantes, túnel por la Tierra, celular en 1969, Cleopatra, café, dormir con medio cerebro, dos soles, regenerarse como ajolote, sin lluvia, camarón mantis, imprenta, baterías eternas, sal, Júpiter, Luna más cerca, dejar de dormir, Tierra sin inclinación, romanos con electricidad, aviones, olfato de perro, un solo idioma, saltar en Marte, velocidad de la luz, no sentir dolor, Pangea, tiburones en tierra, Gran Pirámide, GPS, hielo que se hunde, hibernar.

Dame un solo archivo JSON, exactamente así:
{"kind": "sonia", "episodes": [{"series": "Espacio", "premise": "¿Y si...?", "on_screen_hook": "...", "hook": "...", "hook_style": "H1", "beats": [{"line": "...", "image_prompt": "...", "mood": "shock"}], "fact": "Dato real: ...", "fact_mood": "mindblown", "ending": "...", "ending_style": "E1", "title": "...", "description": "...", "tags": ["..."], "source_url": "https://..."}]}

LÍMITES
- series: Espacio, Cuerpo humano, Planeta Tierra, Animales, Historia, Tecnología o Cotidiano
- on_screen_hook: máximo 30 caracteres
- hook: 4 a 8 palabras. ending: 3 a 7 palabras
- hook_style: H1 pregunta, H2 afirmación atrevida, H3 "crees que X, pero", H4 cuenta atrás
- ending_style: E1 pregunta para comentar, E2 parte 2 mañana, E3 vuelve al inicio
- beats: exactamente 3. line: 5 a 9 palabras. mood: shock, think, mindblown, smirk, yikes o listen
- image_prompt: en inglés, fotorrealista, vertical, un solo sujeto claro, sin texto, manos de cerca, pantallas, mapas ni relojes
- fact: 8 a 14 palabras. fact_mood: mindblown, think o shock
- title: 3 a 9 palabras, menos de 60 caracteres
- description: una o dos frases. tags: 5 a 10
- source_url: la página donde comprobaste el dato
```

## Angel

```
Write 7 episodes for "Angel's Form Check", YouTube Shorts hosted by Angel Reyes, an AI yoga and mobility coach: calm, confident, warm, a little teasing, never preachy. Each Short shows one form mistake and its one-line fix. Angel says only two lines: the hook and the cue.

Write one episode for each topic, and copy the topic name exactly:
- arms-up-shrug: arms overhead. Wrong: shoulders shrugged up to the ears. Right: shoulders down, long neck.
- hip-flexor-arch: kneeling hip flexor stretch. Wrong: lower back arched, belly forward. Right: tall torso, tailbone tucked.
- squat-knees-cave: wide squat. Wrong: knees fall inward. Right: knees out in line with the toes, chest tall.
- tree-hip-out: tree pose. Wrong: foot pressed on the knee, hip jutting out. Right: foot on the inner thigh, hips level.
- side-lunge-cave: side lunge. Wrong: knee caves in, chest drops. Right: knee over the toes, hips back, chest up.
- calf-raise-roll: calf raise. Wrong: ankles roll outward. Right: ankles straight, weight over the big toes.
- standing-side-bend: standing side bend. Wrong: hips pushed out, torso twisting. Right: hips centered, chest facing forward.

RULES: safe, mainstream fitness advice only. No medical claims, no weight loss promises, no comments about bodies or looks, nothing suggestive. Spoken lines use short, common words that are easy to say, and numbers written as words.

Give me one JSON file, exactly in this shape:
{"kind": "angel", "episodes": [{"topic": "arms-up-shrug", "on_screen_hook": "...", "hook": "...", "fix_text": "...", "cue": "...", "title": "...", "description": "...", "tags": ["..."]}]}

LIMITS
- on_screen_hook: 20 characters at most, for example "KNEES CAVING IN?"
- hook: 5 to 9 words, starts mid-thought, no hello
- fix_text: 22 characters at most, for example "Push knees out"
- cue: 10 to 16 words, one coaching cue plus "Try this and tell me how your hips feel." or "Save this for later."
- title: 3 to 7 words, under 55 characters, no emoji
- description: one or two plain sentences
- tags: 4 to 8
```
