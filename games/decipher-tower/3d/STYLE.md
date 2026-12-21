# Decipher Tower 3D: art brief for floor 1

The first version of the game (now `../2d/`) was one flat front view of a hall, with no character in it. It
looked too flat. The 3D version keeps the same puzzles and changes how they are shown: a real 3D tower with
strong volume, terraces on several levels, and a small character who walks to things.

Code comments sometimes call the 2D version "v1".

## Inspiration: borrow ideas, never copy

The look comes from a kind of puzzle game where a tiny traveller explores large, calm architecture seen from
high above, almost like an isometric model on a table.

**Borrow these ideas:**
- **Camera:** high angle, close to isometric, so the floor reads like a model you could pick up.
- **Scale:** the architecture is the main thing on screen; the character is small.
- **Architecture:** terraces on several levels joined by stairs, arches and balustrades, and a tower that rises out
  of the top of the frame.
- **Shading:** each face of a block gets one flat tone, with coloured (not grey) shadows.
- **Lines and space:** thin ink outlines and a large, quiet sky.
- **Simplicity:** simple shapes, few polygons, a small bold palette.

**Never copy:**
- writing systems, glyphs or symbols from any game (our "language" is Python code);
- characters: no hooded, masked or robed travellers, no cone-hat princesses, no bird people;
- specific buildings, compositions or colour combinations from any game, film or picture;
- names, titles or logos. The game is called Decipher Tower and never names other games.

## Camera

- **Default view:**
  - a perspective camera with a narrow lens (vertical field of view 20°), far away, so the scene reads almost
    like an isometric model but keeps a little depth;
  - azimuth 45°: in Blender coordinates the camera sits on the −X, −Y side and looks toward +X, +Y;
  - elevation about 32°.
- **Opening shot:** the whole tower first; after about 3 seconds the camera moves in to the character.
- **Play view:** the camera follows the character and only pans when the character nears the edge of the screen.
  On a computer the character is about 6–7% of the screen height. (An earlier, farther view made it about 3%,
  which was too small to follow.) On a phone held upright the camera stays farther back, so the whole play area fits.
- **Player controls:**
  - drag to turn the view, about ±35° around the vertical axis, plus a little up and down;
  - scroll or pinch to zoom; fully out shows the whole tower;
  - a recentre button (⌖).
- **On interaction:** the camera moves in to frame the object, so the text carved on it can be read. It may turn to
  face the object straight on, even past the ±35° limit, and moves back when the player leaves.

## Scale (metres)

- character: 1.5 m tall;
- door (the portal): about 3.6 × 5.5 m;
- speaking stone face: about 3.6 × 1.6 m;
- tablets: face about 2.0 × 1.0 m, at chest-to-head height;
- terraces: levels differ by 1.2–3 m; stair risers are 0.2 m; paths are at least 1.6 m wide;
- tower core: about 18–22 m wide and at least 70 m tall, in tiers that step inward.

The character wears an indigo coat and a saffron scarf, with a faint ring on the ground under it, so it can be
found straight away.

## Architecture (floor 1, "the Hall of First Words")

- **Tower core:** stepped, with deep vertical fins and tall slit or arched windows. Its front corner is cut off and
  holds a large arched door, which faces the default camera at the top of a wide stair.
- **Terraces:** two or three levels, L- or U-shaped, around the tower base. Every outer edge has a balustrade.
  Below the edges the structure drops away into a sea of cloud.
- **Details:** an arcade, a round platform for the speaking stone, cypress-like trees in planters (simple cones or
  capsules), a narrow channel of water, long cloth banners on the tower, and one landmark of our own, such as a
  sundial.
- **Above floor 1:** the terraces of floors 2 and 3 are visible and get paler with height, as if seen through haze.
- **Forms:** simple low-poly shapes with crisp edges (a small bevel is fine). Every element must read at small size.

## Palette (hex)

- **Stone (lit / mid / shadow):** #F4F2EE / #DCD7E4 / #B3AACB. Neutral white with lavender shadows.
  **No cream or yellow cast anywhere.**
- **Darker stone and trim:** #CFC0B6, #B9998F, #7E6A6E.
- **Accents, kept small:**
  - terracotta #C4583F and coral #E07F64 for domes, roofs and banners;
  - saffron #E3AE4C for the lamp, sun motifs and the character's scarf;
  - teal #1F6B70 and #3E9898 for the door and the edges of the water;
  - aqua #A8D5D0 for the water;
  - indigo #35457E for the character's coat and some banners;
  - lavender #A79FC6.
- **Plants:** #3D6B57, #5F8F6A, #A8C48C.
- **Ink lines:** #2A2440 near the camera, fading toward #8A87A6 with distance.
- **Sky and clouds:** sky from #7FB8C9 at the top to #E9F1EE at the horizon; clouds #FFFFFF with lavender shade #D9D5E8.
- **Avoid:** a beige, cream or yellow tint over the scene; orange with grey-blue as the main scheme; neon colours;
  many accents in one view. The scene stays mostly white and lavender.

## Shading and light

- **Toon bands:** three flat bands (lit, mid, shadow). The shadow band is lavender, never grey.
- **Sun:** high and to the left of the default view. The direction toward the sun in Blender coordinates is about
  (−0.35, 0.25, 0.90); the exact value is the `Sun_Dir` node in [CONTRACT.md](CONTRACT.md).
  Top faces get the lit band, walls facing −X the mid band, walls facing −Y the shadow band, so every block shows
  three clearly different tones.
- **Cast shadows:** crisp to slightly soft, falling toward the right of the screen. They are what makes the terraces
  read as 3D.
- **Lamp:** when lit, a warm saffron glow and a pool of light on the floor.
- **Haze:** the upper tiers and the far clouds fade toward the sky colour.

## Lines

- Outlines on silhouettes and creases, about 1–1.5 px at 1440 px width, ink #2A2440.
- Far scenery gets lighter, thinner lines.
- No outlines on clouds or the sky.

## Checklist for changes

1. At first glance the scene reads as a 3D architectural model, not a flat picture.
2. The character is small but can be found immediately.
3. There are at least three clearly different heights, joined by stairs.
4. Shadows make the volumes obvious, and they are lavender, not grey.
5. No cream or yellow cast; colours follow the palette above; accents are few.
6. The door and the speaking stone are the focus, and there is plenty of empty sky.
7. Things you can use stand out: tablets carry numbers, hovering highlights an object, carved text is readable once
   the camera has moved in.
8. Nothing is traced or copied from another work.
