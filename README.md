# Vermeer's Music Lesson

Step inside Vermeer's *The Music Lesson*, walk around the sunlit room, and turn around to see the half he never painted.

[![The room of The Music Lesson in the browser: a woman at the keyboard, a gentleman beside her, sun on the wall](screenshot.png)](recordings/demo/02-turning-round-to-the-half-he-never-painted.mp4)

**[▶ Watch the demo](recordings/demo/02-turning-round-to-the-half-he-never-painted.mp4)** (0:21), or [see her hands play](recordings/demo/07-her-hands-play-the-notes-you-hear.mp4) (0:20)

## Run it

```
npm install
npm run dev
```

Open the address it prints in a browser with a real graphics card. Click **Step inside**. Drag to look, click the floor to walk, or use W A S D. Turn your sound on. The button at the top right switches it on and off.

More clips, including a full visit and how it was built, are listed in [recordings/README.md](recordings/README.md).

Things to try: turn round, watch her hands from beside the window, walk up to the gentleman, press the keys of the virginal, look into the tilted mirror, and go into the dark room at the back.

## How it works

**Finding where Vermeer sat.** The floor is a grid of square marble tiles, so it works like a ruler. `tools/solve_viewpoint.py` takes the tile corners measured off a scan of the painting and solves for the eye that would see them that way. It lands 5.64 m from the far wall and 1.06 m above the floor. The page opens with a camera at that exact spot, so the 3D room sits behind the painting line for line, and the paint can dissolve into it.

**The light.** Blender follows the daylight around the room once and saves it as two sets of pictures: what the sky does, and what the sun does. The browser mixes the two as clouds pass. The mirror, the shiny floor, the leaf shadows in the sun, the haze in the sunbeam, the people's movements and the dark room are all worked out live.

**The dark room.** Some people think Vermeer worked with a camera obscura: a dark box with a lens in the front. If you put a wall behind the solved viewpoint, the lens throws a picture on it that is close to the size of the real canvas. That is the discovery in Philip Steadman's book *Vermeer's Camera*. Go inside and the room appears on the wall, upside down and live. Click it to lay the painting over it.

**The people.** Both figures started as rough AI-made 3D models that looked like wax. I rendered each one flat from the front, back and sides, had an image model turn those renders into photographs, and projected the photographs back onto the models. `tools/project_people.py` works out which picture sees which bit of cloth.

**How they move.** The page knows which note comes next, so her hands travel to the keys just before each one and a finger presses it. The rest is layered on in `src/life.js`: breathing, weight moving from foot to foot, heads that turn, eyes that blink and glance, a skirt that follows late, and his fingers keeping time on the lid. Nothing is a recorded loop, so it never repeats exactly.

**The music.** You are hearing a real Flemish harpsichord, recorded note by note. The page plays Froberger's Suite VII from its notes, places the sound at the instrument, and moves the keys as they are played.

**Slow computers.** The page watches its own speed. If the graphics card cannot keep up, it draws fewer pixels instead of fewer frames.

## What is real and what is a guess

- What you see from the front follows the painting.
- The big picture on the wall is Dirck van Baburen's *Roman Charity*, turned left to right because Vermeer shows it in reverse. His version is slightly different, and he shows only its left edge.
- The painter's half is invented, but the furniture comes from the list made of Vermeer's house in February 1676: two Spanish chairs, a cane with an ivory knob, two easels, three palettes, six panels, ten canvases, three bundles of prints, a desk, an oak pull-out table and a small cupboard with drawers. ([Montias's list](https://www.essentialvermeer.com/inventory.html), [Kees Kaldenbach on the front room](https://kalden.home.xs4all.nl/vermeer-info/house/h-bovenvoorkamer-eng.htm))
- The camera obscura is a theory. Nobody has found one, and the list does not mention it.
- Vermeer's windows are usually thought to face north. Direct sun is my licence.

## Where everything comes from

| What | Source | Licence |
|---|---|---|
| *The Music Lesson*, *The Little Street* (the view from the window) | Royal Collection scan and Rijksmuseum, via Wikimedia Commons | Public domain |
| *Roman Charity*, Dirck van Baburen | Wikimedia Commons | Public domain |
| Map of Delft, Joan Blaeu, 1649 | Wikimedia Commons | Public domain |
| Virginal decoration: [Ruckers muselar, 1622](https://www.metmuseum.org/art/collection/search/505004) and [double virginal, 1581](https://www.metmuseum.org/art/collection/search/503676) | The Met, open access | CC0 |
| Table carpet: [Ushak carpet](https://www.metmuseum.org/art/collection/search/445311) | The Met, open access | CC0 |
| Wood, plaster and linen | [Poly Haven](https://polyhaven.com) | CC0 |
| Marble 006 and 012 | [ambientCG](https://ambientcg.com) | CC0 |
| Froberger, Suite VII | [Mutopia](https://www.mutopiaproject.org) 2013/02/21-353 | CC0 |
| Flemish harpsichord recordings | [Versilian Community Sample Library](https://github.com/sgossner/VCSL) | CC0 |
| IM Fell DW Pica | [Igino Marini's Fell Types](https://iginomarini.com/fell/) | OFL |
| The two people: 3D meshes, and the pictures of their faces, hair, skin and clothes | Made with AI in Higgsfield | Own output |

Everything else in the room (the building, furniture, windows, virginal, viol, jug, easels) is modelled by the scripts in `blender/`.

## What inspired it

People are building whole scenes live in the browser at the moment, such as [this black hole flight game](https://www.reddit.com/r/vibecoding/comments/1yrzg8e/) and ["This isn't footage. It's code"](https://www.tiktok.com/@gabrielmalochwy/video/7724453530571967777). I wanted to do it with a place that exists only as a painting.

## What doesn't work yet

- It wants a real graphics card. On the built-in graphics I tried, it ran at 60 frames a second most of the time, with dips to 30 and a softer picture.
- The first load is about 63 MB, because the light is stored as pictures.
- The people play, listen and look about, but they never walk or answer. Her fingers bend as a group near the key, not joint by joint. From some angles very close up, you can tell they are 3D models.
- It has been tested only in Chrome on Linux, and never on a phone.

## Three ideas for taking it further

1. Let the light follow a whole day, from grey morning to candles.
2. Do the same with *The Concert* or *The Art of Painting*, and connect the rooms with a door.
3. Put a brush in the visitor's hand in the dark room, so they can trace the projection the way Vermeer may have done.
