# Behind Vermeer

Step inside Vermeer's *The Music Lesson*, walk around the sunlit room, and turn around to see the half he never painted.

[![SCREENSHOT_ALT](screenshot.png)](recordings/demo/CLIP)

**[▶ Watch the demo](recordings/demo/CLIP)** (LENGTH)

## Run it

```
npm install
npm run dev
```

Open the address it prints in a browser with a real graphics card. Click **Step inside**. Drag to look, click the floor to walk, or use W A S D. Turn your sound on.

Things to try: turn round, walk up to the gentleman, press the keys of the virginal, look into the tilted mirror, and go into the dark room at the back.

## How it works

**Finding where Vermeer sat.** The floor is a grid of square marble tiles, so it works like a ruler. `tools/solve_viewpoint.py` takes the tile corners measured off a scan of the painting and solves for the eye that would see them that way. It lands 5.64 m from the far wall and 1.06 m above the floor. The page opens with a camera at that exact spot, so the 3D room sits behind the painting line for line, and the paint can dissolve into it.

**The light.** Blender follows the daylight around the room once and saves it as two sets of pictures: what the sky does, and what the sun does. The browser mixes the two as clouds pass. The mirror, the shiny floor, the haze in the sunbeam, the people's movements and the dark room are all worked out live.

**The dark room.** Some people think Vermeer worked with a camera obscura: a dark box with a lens in the front. If you put a wall behind the solved viewpoint, the lens throws a picture on it that is close to the size of the real canvas. That is the discovery in Philip Steadman's book *Vermeer's Camera*. Go inside and the room appears on the wall, upside down and live. Click it to lay the painting over it.

**The music.** You are hearing a real Flemish harpsichord, recorded note by note. The page plays Froberger's Suite VII from its notes, places the sound at the instrument, and moves the keys as they are played.

## What is real and what is a guess

- What you see from the front follows the painting.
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
| The two people: reference pictures, 3D meshes and face close-ups | Made with AI in Higgsfield | Own output |

Everything else in the room (the building, furniture, windows, virginal, viol, jug, easels) is modelled by the scripts in `blender/`.

