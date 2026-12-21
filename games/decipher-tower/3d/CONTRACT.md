# Scene ↔ engine contract (floor 1 GLB)

The scene script (`scene/build.py`) builds `build/floor1.glb` in Blender. The engine loads it in three.js. Both sides follow this file exactly. If a change is needed, edit this file first and add a note at the bottom with the reason.

## Units and axes

- **Units:** metres.
- **Axes:** Blender is Z-up. The glTF exporter (default "+Y up") maps Blender (x, y, z) to three.js (x, z, −y). Every position below is in **Blender** coordinates.
- **Floor heights:** the lower terrace walking surface is z = 0. The character is 1.5 m tall.
- **Default camera:** looks from the −X, −Y side toward +X, +Y (see STYLE.md).

## Export settings

Use `bpy.ops.export_scene.gltf` with these settings:
- `export_format='GLB'`;
- `export_apply=True` (modifiers applied);
- `export_extras=True` (custom properties go to `userData`);
- `export_yup=True`;
- `export_lights=False`, `export_cameras=False`;
- no Draco: three.js has no decoder in our offline bundle.

Empties export as plain nodes, keeping their names. Blender object names become node names. Watch for Blender's automatic `.001` suffixes: names in the table below must match exactly.

## Required nodes

| Node | Type | Meaning / rules |
|---|---|---|
| `T1` … `T5` | empty (parent) | One wall tablet each. Children are the tablet body meshes plus `Tn_Face`. Clicking any mesh under `Tn` picks tablet n. |
| `T1_Face` … `T5_Face` | mesh, one quad | The tablet's writing surface. **Exactly 2.0 × 1.0 m** (aspect 2:1). It sits 3–5 mm in front of the tablet body, with its normal pointing out toward the viewer. UVs: u = 0→1 from left to right as seen from the front, v = 0→1 from bottom to top. Give it its own material named `Face`. The engine replaces that material with a canvas texture; it must set `texture.flipY = false` because of glTF UV conventions. |
| `Stone` | empty (parent) | The speaking stone: a monolith on a round dais. Clicking any mesh under it picks `stone`. |
| `Stone_Face` | mesh, one quad | The stone's slate, where output text appears. **Exactly 3.2 × 1.6 m** (aspect 2:1). Same UV, offset and material rules as the tablet faces. |
| `Door` | empty (parent) | The portal. Clicking any mesh under it picks `door`. |
| `Door_L`, `Door_R` | mesh | The two leaves. **Each object's origin sits on its hinge line** (the outer vertical edge of the leaf), with no rotation applied. The engine opens them by rotating about the world vertical axis through the origin: `Door_L` by +100° and `Door_R` by −100° (Blender Z; three.js Y), so both swing away from the camera into the tower. Check this in a test render. |
| `Door_Plaque` | mesh, one quad | A plaque above or beside the door showing the door's rule. **2.0 × 1.0 m**, same rules as `Tn_Face`. |
| `Lamp` | empty (parent) | A standing lamp near T2. Clicking any mesh under it picks `lamp`. |
| `Lamp_Glass` | mesh | The glass. Its material is named `LampGlass`. The engine makes it emissive when the lamp is lit. |
| `Lamp_Light` | empty | Inside the glass, where the engine puts a warm PointLight when lit. |
| `Lamp_Pool` | mesh, disc | A flat disc 2 cm above the floor under the lamp, radius about 2.2 m, material `LampPool`. The engine hides it when the lamp is off and shows it as an additive glow when it is on. |
| `Spot_T1` … `Spot_T5`, `Spot_Stone`, `Spot_Door`, `Spot_Lamp` | empty | Where the character stands to use that object: on the walking surface, about 1.4–1.8 m in front of the object, inside the `Walk` area. |
| `Start` | empty | Where the character spawns on the lower terrace. |
| `Exit` | empty | About 4 m inside the open portal, on `WalkLocked`. Reaching it finishes the floor. |
| `Walk` | mesh (one object, may be multi-part) | **Invisible walkable surface**: the tops of every terrace, landing and dais the character may stand on, plus a straight ramp laid over each stair (from bottom nosing to top nosing). Leave out (cut holes for) anything solid that stands on the floor: walls, columns, planters, the stone, the lamp post, balustrade posts, and so on. It lies exactly on the visible floor surfaces (ramps sit on the stair nosings). Material `Walk`. The engine hides it and samples it for navigation. |
| `WalkLocked` | mesh | Same as `Walk`, but for the threshold and the stair inside the portal. It only becomes walkable once the door is open. Material `Walk`. |
| `Sun_Dir` | empty | Placed at (to-sun direction × 10) from the world origin, e.g. (−3.5, 2.5, 9.0). The engine normalises its position and uses it as the sun direction. Blender preview renders use the same direction. |
| `View_Default` | empty | The default camera's look-at point. Custom property `dist` (float, metres) = the default camera distance at 20° vertical FOV, 32° elevation and 45° azimuth from the −X, −Y side. |

## Optional nodes and naming conventions

- **`Far`:** an empty parenting far scenery (cloud sea, distant mesas, the faded upper tower). The engine gives everything under `Far` no shadows, lighter ink and more haze.
- **Clouds:** any mesh whose name starts with `Cloud` is drawn with no ink outline and a soft, almost unlit white/lavender toon.
- **`Water`:** material name for water surfaces. The engine may add a gentle shimmer.
- **`Banner`:** names starting with `Banner` mark cloth the engine may sway slightly. Keep each origin at its top edge.
- **`Upper`:** an empty parenting floors 2 and above (decorative). The engine may fade them with height haze.
- **`Npc_1`, `Npc_2`, ...:** empties on walkable or decorative ledges where the engine places tiny idle townsfolk, built with the character builder in other colours, to give a sense of scale. Each empty's local −Y axis is the direction the figure faces.
- **`Landing2`:** an empty on the floor-2 terrace that the camera rises to at the end of the floor.
- **Material naming:** name each material after its palette role (`Stone`, `StoneMid`, `Trim`, `Terracotta`, `Saffron`, `Teal`, `Aqua`, `Indigo`, `Green`, `GreenLight`, ...). Its base colour must be the exact hex from STYLE-3D.md (in sRGB; the glTF exporter writes linear values, and three.js converts back).

## Visibility rules for interactive objects

- From the default view, every `Tn_Face`, `Stone_Face`, `Door_Plaque` and both door leaves must be visible, not hidden behind other geometry, and turned no more than 55° away from the camera direction.
- Tablets are mounted at about 1.3–2.3 m (bottom to top edge), on walls the player can walk up to.
- Path length on `Walk` from `Spot_Stone` to any other `Spot_*` should be no more than about 18 m.

## Budgets

- About 150k triangles at most for the whole GLB.
- Under 6 MB raw; it is gzip-inlined into the HTML.
- Under 400 meshes after export: join static decorative pieces that share a material. Do not join interactive parents or anything named in the tables above.

## Change log

- 2026-12-15: first version.
