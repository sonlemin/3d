# Free sources for models, animation, textures and look references

Every page below was checked on **2026-12-22**, unless a row says otherwise.

## How to read this file

- Licence needed: commercial use allowed, and the raw files may be shared again, because the repository is public.
- **CC0**: no conditions. **CC BY 4.0**: usable, but the credit line must ship with the game and sit in the repository (section 10).
- "Tris" is what the page or its public record shows. "Not shown" means nobody stated it.
- No model was opened in Blender, so mesh quality, weights and scale are unknown until import.
- Remarks on what suits the game are my judgement. Licences, authors and numbers come from the pages.

## Short list

| Need | First choice | Licence | Second choice |
|---|---|---|---|
| First-person hands | Godot XR Tools hands | CC0 | WRAD ARMS (whole arms, 1,200 tris) |
| Full arms or a custom body | MPFB (MakeHuman inside Blender) | output CC0 | Blender Studio base meshes, CC0 |
| Undead bodies | MPFB body, reshaped three ways | output CC0 | Skeleton with rig (Gord Goodwin), CC0 |
| Animation | Mesh2Motion | CC0 | Quaternius Universal Animation Library 1 and 2, CC0 |
| Small props | The Base Mesh | CC0 | Poly Haven, CC0 |
| Houses | Quaternius Medieval Village MegaKit | CC0 | Medieval Buildings Pack (System G6), CC0 |
| Textures | Poly Haven, ambientCG | CC0 | none needed |
| Look references | Cleveland Museum of Art, Rijksmuseum | open access / public domain | Wikimedia Commons (Doré) |

**No CC0 model was found for a grappling hook or a gallows.** Model both. The bale hook in section 4 is a good start for the hook, and print 6 in section 6 shows the gallows timber.

**Which real things a model is made after** stands in the first lines of its script in `make/`, with addresses; what is shown in a picture or used in a model stands in `CREDITS.md`. The best places to find them were Europeana (museums, with a licence for each picture), Google Patents, the Internet Archive and Wikimedia Commons.

## 1. Hands, arms and base bodies

### Best picks

| Asset and page | Author | Licence as written | Format | Tris | Notes |
|---|---|---|---|---|---|
| **Godot XR Tools hands** https://github.com/GodotVR/godot-xr-tools/tree/master/addons/godot-xr-tools/hands | Miodrag Sejic (DigitalN8m4r3) | License.md: "has waived all copyright and related or neighboring rights to Hand Models for the Godot XR Tools", CC0 1.0 | .gltf and .blend | per hand: bare 3,052, bare low 938, with nails 3,408, glove 3,490, glove low 1,160 (my count) | Left and right, 26-joint skin, about 35 poses stored as Godot .res files (grips, grip shaft, hold, pinch). Hands only: how much forearm is included was not checked, so plan a sleeve or cuff over the end. |
| **WRAD ARMS** https://wriks.itch.io/wrad-arms | wriks | "Creative Commons Zero v1.0 Universal" | GLB, FBX, OBJ | 1,200 | Whole arms, IK rig, one 512 texture, two skin colours. The page says no generative AI was used. Late-1990s shooter look; the angular shapes may suit a woodcut. |
| **MPFB 2.0.18** (MakeHuman for Blender) https://extensions.blender.org/add-ons/mpfb/ | MakeHuman community | Add-on code is GPL v3 or later. Its LICENSE.md says base mesh, targets, textures, clothes, rigs and poses are "released under CC0 1.0 Universal" and "there is no limitation on what you can do with this combined output" https://github.com/makehumancommunity/mpfb2/blob/master/LICENSE.md | works in Blender 4.2 LTS or later | set by you | Build a body, choose a rig (game_engine, Rigify and others), keep the forearms and hands, delete the rest. Can be scripted: https://github.com/makehumancommunity/mpfb2/blob/master/script_samples/index.md |
| **Blender Studio base meshes** https://studio.blender.org/training/stylized-character-workflow/base-meshes/ | Julien Kaspar | "License CC-0" | .blend, 3.1 MB | not shown | No rig. |

MPFB asset packs: the system assets pack is all CC0 (https://static.makehumancommunity.org/assets/assetpacks/makehuman_system_assets.html). Other packs mix CC0, CC BY and AGPL 3, so check each asset's own line, and the first lines of its `.mhclo` file. Used here since 2026-12-24: three suits, two pairs of boots (`CREDITS.md`).

### Also usable

| Asset and page | Author | Licence | Format | Tris | Notes |
|---|---|---|---|---|---|
| fps arms (rigged only) https://opengameart.org/content/fps-arms-rigged-only | para | CC0 | .blend, .fbx | about 8,000 | IK rig with finger-curl bones, 1024 texture, 2015. |
| Low Poly Arms (Rigged) https://opengameart.org/content/low-poly-arms-rigged | DevMops | CC0 | FBX, .blend (Rigify), PNG | not shown | 307.6 KB, 2023. |
| Universal Base Characters https://quaternius.com/packs/universalbasecharacters.html | Quaternius | CC0 | FBX, glTF | about 13,000 | The free part has only two very muscular bodies. The .blend is in the paid version. |
| Human Base Meshes bundle 1.4.1 https://download.blender.org/demo/asset-bundles/human-base-meshes/ | Blender Studio and community | CC0, read in Blender's own repository, **not** on the download page (section 9) | .blend, about 50 MB | not shown | Realistic and stylised bodies plus separate realistic hands. No rig. |
| First Person hands rigged https://sketchfab.com/3d-models/first-person-hands-rigged-547a45535f0c4fe787948f7a7a6a88db | David Fischer | CC BY 4.0 | .blend, .fbx | 8,152 faces | |
| First Person arms https://sketchfab.com/3d-models/first-person-arms-e3c42c05b22944e5839deb8e003f0987 | DJMaesen | CC BY 4.0 | Sketchfab download | about 7,200 | Gloved, rigged. |
| Rigged Low Poly FPS Hands https://sketchfab.com/3d-models/rigged-low-poly-fps-hands-c0d32b85e1ff4c4aa710d416545104b1 | hvarley | CC BY 4.0 | Sketchfab download | 2,148 faces | |

## 2. Bodies for the three kinds of dead

**Advice:** make one thin MPFB body and one rig, then change proportions for each kind: gaunt for the climber, long-limbed for the diver, small with a large head for the hatchlings. A shared rig lets all three use the animations in section 3. The skeletons below supply bones to show through.

| Asset and page | Author | Licence | Format | Tris | Notes |
|---|---|---|---|---|---|
| **MPFB body** (section 1) | MakeHuman community | output CC0 | Blender | set by you | Best base for all three. |
| **Skeleton with rig** https://opengameart.org/content/skeleton-with-rig | Gord Goodwin | CC0 | .blend, 1.7 MB | not shown | Rigged, 2010. |
| **Skeleton** https://blendswap.com/blend/17281 | MZiemys | CC0 1.0 | .blend, 6.31 MB | not shown | "A detailed model of a human male skeleton". No rig mentioned. |
| **Human Basemeshes** https://opengameart.org/content/human-basemeshes | pistachio | CC0 | .blend, 225 KB | 1,152 and 1,158 | Rigged, with UVs. Good for hatchlings and distant figures. |
| Human Skeleton Rigged https://blendswap.com/blend/13239 | Shachar, model by momentum | CC BY 4.0 | .blend, 1.94 MB | not shown | Rigify. Credit both names. |
| Human skeleton asset https://sketchfab.com/3d-models/human-skeleton-asset-9bf40875ede942a9b990099b3489f683 | GPuppeteer3D (JoseGP3D) | CC BY 4.0 | .blend | 5,976 faces | No rig. |
| Mobile Ready Zombie https://opengameart.org/content/mobile-ready-zombie | Lucian Pavel | CC0 | see page | 1,938 | No rig. |
| KayKit Skeletons https://kaylousberg.itch.io/kaykit-skeletons | Kay Lousberg | CC0; the author asks people not to resell unmodified copies | FBX, glTF | not shown | Four, rigged and animated. Cartoon proportions: use for tests only. |
| Zombie Apocalypse Kit https://quaternius.com/packs/zombieapocalypsekit.html | Quaternius | CC0 | FBX, OBJ, glTF, .blend | not shown | Four animated enemies. Cartoon proportions. |

No ready-made climber, diver or hatchling was found.

## 3. Animation

| Library and page | Author | Licence as written | Format | What is in it |
|---|---|---|---|---|
| **Mesh2Motion** https://github.com/Mesh2Motion/mesh2motion-assets (site https://mesh2motion.org/) | Scott Petrovic | "Free for personal or commercial use. Licensed under CC0." | .blend, one clip per file, made for Blender 4.5; the web app exports GLB and FBX | About 250 human clips, listed below |
| **Universal Animation Library** https://quaternius.com/packs/universalanimationlibrary.html | Quaternius | CC0 | FBX, GLB | 45 free clips |
| **Universal Animation Library 2** https://quaternius.com/packs/universalanimationlibrary2.html | Quaternius | CC0 | FBX, GLB | 42 free clips, including Idle_Lantern, ClimbUp 1m, LayToIdle, Overhand Throw, TreeChopping, Zombie_Idle, Zombie_Scratch, Zombie_Walk_Fwd |
| **KayKit Character Animations** https://kaylousberg.itch.io/kaykit-character-animations | Kay Lousberg | CC0 | FBX, glTF | 161 clips, including crawling, sneaking, hammering and skeleton idle, walk and spawn. No climbing. |
| **100STYLE** https://zenodo.org/record/8127870 | Ian Mason and others | CC BY 4.0 | BVH, 60 fps, 28 bones, 1.47 GB | Walk, run, sidestep and idle in 100 styles, including Zombie, InTheDark, LimpLeft, DragRightLeg, Old, BentForward |

Useful Mesh2Motion clips. Files are under `rigs/human`, named `animation-human-<clip>.blend`:

- **Climber:** climb-ladder, climb-wall, climb-pipe, climbup-1m_RM, ledge-hang, ledge-climb-up, rope-hang, rope-swing
- **Diver:** freefall, tumbling, jump-land, land-three-point
- **Hatchlings:** crawl, crawl-RM, crouch-walk
- **All the dead:** the `zombie` set (two idles, rise, run, scratch, three walks, yell), walk-injured, drunk-walk
- **The warden:** idle-lantern, idle-listening, idle-rail, idle-rail-call, hammering, rope-pull, two-handed-overhead-slam, two-handed-horizontal-swing, melee-hook, tightrope-walk, shiver

Avoid two places in that repository: `3d-models/CC-SA` (share-alike) and `CC0-packs/psx-lowpoly` (section 7).

Not found: a hand-over-hand rope climb and a head-first dive. Start from rope-hang with climb-ladder, and from freefall.

## 4. Props and buildings

**The Base Mesh** is CC0 across the site. The statement is on its FAQ, not on each asset page: "these models are under the CC0 licence" (https://www.thebasemesh.com/faq). Files are .fbx, .obj and .glb, with UVs, no texture and no login. The pages opened give no author name.

**Poly Haven** states CC0 on every asset page, and says files may be shared "or even in a product you sell" (https://polyhaven.com/license). Files are Blend, glTF, FBX and USD. Counts are high, so reduce them.

| Need | Page | Author | Licence | Tris |
|---|---|---|---|---|
| Lantern | https://www.thebasemesh.com/asset/lantern-01 | The Base Mesh | CC0 | 2,208 |
| Lantern | https://www.thebasemesh.com/asset/lantern-02 | The Base Mesh | CC0 | 1,446 |
| Lantern, wooden | https://polyhaven.com/a/wooden_lantern_01 | James Ray Cock | CC0 | 8,321 |
| Hammer | https://polyhaven.com/a/cross_pein_hammer | Tics | CC0 | 2,124 |
| Hammer | https://www.thebasemesh.com/asset/hammer | The Base Mesh | CC0 | 1,240 |
| Hammer, wooden | https://polyhaven.com/a/wooden_hammer_01 | James Ray Cock | CC0 | 3,617 |
| Sledgehammer | https://www.thebasemesh.com/asset/sledgehammer | The Base Mesh | CC0 | 920 |
| Hand hook (start for a grappling hook) | https://www.thebasemesh.com/asset/bale-hook | The Base Mesh | CC0 | 312 |
| Grappling hook | https://sketchfab.com/3d-models/grappling-hook-86e25eac0bce48f8a03bacf48c4ec468 | Leafdroid | **CC BY 4.0** | 1,124 faces |
| Rope, twisted | https://www.thebasemesh.com/asset/rope-twist-01 | The Base Mesh | CC0 | 2,688 |
| Rope, knot | https://www.thebasemesh.com/asset/rope-knot-01 | The Base Mesh | CC0 | 9,600 |
| Rope rail with posts | https://opengameart.org/content/rope-fence | Clint Bellanger | CC0 | about 200 polys |
| Rope coils, chain, hanging lantern, barrels, flasks, buckets | https://quaternius.com/packs/fantasypropsmegakit.html | Quaternius | CC0 | not shown |
| Chain link | https://www.thebasemesh.com/asset/chain-link-01 | The Base Mesh | CC0 | 640 |
| Bell | https://www.thebasemesh.com/asset/bell-01 | The Base Mesh | CC0 | 1,584 |
| Church bell | https://opengameart.org/content/high-poly-church-bell | Lamoot | CC0 | not shown (high) |
| Barrel | https://www.thebasemesh.com/asset/wood-barrel | The Base Mesh | CC0 | 2,576 |
| Barrel | https://polyhaven.com/a/wine_barrel_01 | James Ray Cock | CC0 | 10,820 |
| Flask | https://www.thebasemesh.com/asset/flat-bottomed-flask | The Base Mesh | CC0 | 928 |
| Bottle | https://www.thebasemesh.com/asset/potion-bottle-01 | The Base Mesh | CC0 | 1,400 |
| Planks and beams | https://polyhaven.com/a/modular_wooden_pier | Rico Cilliers | CC0 | 84,780 |
| Wooden bridge | https://opengameart.org/content/wooden-bridge-0 | JamesWhite | CC0 | not shown |
| Post, ladder | https://www.thebasemesh.com/asset/wood-post-01 , https://www.thebasemesh.com/asset/wooden-ladder | The Base Mesh | CC0 | 20, 352 |
| Stone arch | https://www.thebasemesh.com/asset/stone-archway-01 | The Base Mesh | CC0 | 156 |
| Gate, plain wood | https://www.thebasemesh.com/asset/wooden-gate-01 | The Base Mesh | CC0 | 316 |
| Gate, castle door | https://polyhaven.com/a/large_castle_door | Tina | CC0 | 12,640 |
| Gate, iron | https://polyhaven.com/a/large_iron_gate | Josh Dean | CC0 | 38,140 |
| **Houses with windows, stone blocks, plank stairs** | https://quaternius.com/packs/medievalvillagemegakit.html | Quaternius | CC0 | not shown; 176 free pieces |
| Houses, very light | https://opengameart.org/content/medieval-buildings-pack | System G6 | CC0 | 52 to 600 each, 18 items |
| Houses, modular | https://opengameart.org/content/modular-medieval-house-pack-01 | hreikin | CC0 | not shown; 16 houses |

**Advice:** straight planks, beams, posts and stone blocks are quicker to model than to clean up. Use the pier and the bridge as references for proportion. For a town seen at night from outside, the System G6 pack or the MegaKit walls are enough.

CC BY 4.0 alternates: Church Bell (PBR), Wicked_Vixx (tylukex), 2,626 faces, https://sketchfab.com/3d-models/church-bell-pbr-da3aadf646234afb81ca503b1cc840de ; Lantern, Mandrake (mandrake_3d), 3,782 faces, https://sketchfab.com/3d-models/lantern-f0b0ea89f20b4f10bb583c449ae04d9c

## 5. Textures

**Few are worth using.** A full-screen hatching effect draws from light and dark, so colour is mostly lost. Put board gaps, broken edges and big cracks in the geometry. Add one greyscale or normal map per material, at 512 or 1K, with strong contrast. Test one plank under the effect before adding more.

| Surface | Page | Author | Licence |
|---|---|---|---|
| Planks | https://polyhaven.com/a/weathered_brown_planks | Dimitrios Savva, Rico Cilliers | CC0 |
| Planks, medieval | https://ambientcg.com/a/Planks039 | ambientCG | CC0 |
| Rough timber | https://polyhaven.com/a/rough_wood | Rob Tuytel | CC0 |
| Stone blocks | https://polyhaven.com/a/medieval_blocks_03 | Rob Tuytel | CC0 |
| Stone wall | https://polyhaven.com/a/castle_wall_slates | Rob Tuytel | CC0 |
| Iron | https://polyhaven.com/a/rusty_metal_04 | Amal Kumar | CC0 |
| Rope | https://ambientcg.com/a/Rope001 | ambientCG | CC0 |

ambientCG's licence page says: "You can include the raw files in your project, for example a video game" (https://docs.ambientcg.com/license/).

## 6. Public domain prints for the look

All 15 pages were opened and all 15 images were looked at. Cleveland's pages say: "You can copy, modify, and distribute this work, all without asking permission." The Rijksmuseum pages say "Copyright: Public domain".

| # | Work | Page | Good for |
|---|---|---|---|
| 1 | Isaac Weissenbruch, *Standing man with a lantern and a dog*, wood engraving, 1836 to 1912 | https://www.rijksmuseum.nl/en/collection/object/Staande-man-met-een-lantaarn-en-een-hond--766b6906a470e80cbd4de19617b77db2 | The warden: cloak, big hands, lantern hung on a pole. Lines follow the folds. |
| 2 | Mattheus van Bree, *Studies of hands*, lithograph, 1809 to 1839 | https://www.rijksmuseum.nl/en/collection/object/Studies-van-handen--c2ea9a7ea821cd61fb15dda8ace0e274 | **First-person hands:** two views of fists gripping a round shaft, and an open hand. |
| 3 | Michael Snijders, *Study sheet with hands and a portrait of Goltzius*, engraving, c. 1610 to 1672 | https://www.rijksmuseum.nl/en/collection/object/Studieblad-met-tekenvoorbeelden-handen-en-portret-van-Hendrick-Goltzius--3da1710a33f2203b2eefb3681d30e084 | How engraved lines wrap around fingers and fists. |
| 4 | Giovanni Battista Piranesi, *The Prisons: An Immense Interior with a Drawbridge*, etching, 1745 to 1750 | https://www.clevelandart.org/art/1941.26.5 | A heavy timber bridge with rails, seen from below over a void. |
| 5 | Johan Gerard Sinia, *River with rope bridge*, chalk drawing, 1900 to 1910 | https://www.rijksmuseum.nl/en/collection/object/Rivier-met-touwbrug--fb7c641e67acc8badc9126889d230e0d | A sagging bridge across a ravine, with one small figure for scale. |
| 6 | Ernst Buschmann after Henri Leys, *Five men raising a gallows*, wood engraving, 1841 | https://www.rijksmuseum.nl/en/collection/object/Vijf-mannen-richten-een-galg-op-aan-de-voet-ligt-een-lijk--5a65b4cdb42d211f2a144940d07d2b6b | Gallows post, crossbeam, brace and noose. Low light behind dark figures. |
| 7 | Katsushika Taito II, *The Monkey Bridge*, colour woodblock, early 1830s | https://www.clevelandart.org/art/1921.413 | A bridge between two cliffs in flat dark shapes, with clustered roofs on the rock. |
| 8 | Hans Holbein the Younger, *Dance of Death: The Sailor*, woodcut, c. 1526 | https://www.clevelandart.org/art/1929.163 | Ropes, planking and a skeleton in very few lines. |
| 9 | Albrecht Dürer, *Knight, Death, and the Devil*, engraving, 1513 | https://www.clevelandart.org/art/1965.231 | Iron, rock and a decayed face. A walled town high above a dark gorge. |
| 10 | Urs Graf, *Mercenaries and a Woman with Death in a Tree*, woodcut, 1524 | https://www.clevelandart.org/art/1942.118 | **The diver before it drops:** Death sits overhead and nobody looks up. |
| 11 | Francisco de Goya, *The Proverbs: A Way of Flying*, etching and aquatint, 1864 | https://www.clevelandart.org/art/1928.102.13 | Pale figures in the air against solid black. |
| 12 | Gustave Doré, *Inferno*, Canto 22, two demons falling, wood engraving, 1870 edition | https://commons.wikimedia.org/wiki/File:Gottliche_Komodie._T._1,_Die_Holle_1870_%28148618853%29.jpg | **The diver in the air:** tangled falling bodies, pale against a dark cliff. |
| 13 | Agostino Veneziano, *Skeletons (Allegory of Death and Fame)*, engraving, 1518 | https://www.clevelandart.org/art/1993.8 | Dried bodies, part flesh and part bone, crowded against black. |
| 14 | Jan Wandelaar, *Landscape with skeleton*, etching and engraving, 1725 | https://www.rijksmuseum.nl/en/collection/object/Landschap-met-skelet--715107aa853c4aad314d4bc57f975fa6 | Accurate bones from behind: ribs, shoulder blades and pelvis, for modelling. |
| 15 | Samuel Palmer, *The Bellman*, etching, 1879 | https://www.clevelandart.org/art/1966.198 | A small town at night: steep roofs and a few lit windows. |

Rights on print 12: the Commons page has the tag PD-old-100-expired, and the scan is from Polona, Poland's national digital library. All of Doré's *Inferno* plates are also at https://www.gutenberg.org/ebooks/8789, marked "Public domain in the USA".

Three more for darkness and distance, checked the same way:

- Hendrik Goudt, *The Flight into Egypt (Night)*, 1613, https://www.clevelandart.org/art/1943.569 : small separate lights in a black landscape, and how little each one reaches.
- Rembrandt, *The Star of Kings: A Night Piece*, c. 1651, https://www.clevelandart.org/art/1993.40 : one lantern in near-black.
- *Nuremberg Chronicle: Topographical View of Basle*, 1493, https://www.clevelandart.org/art/1942.539 : a whole walled town seen from outside.

Also worth a look, found while the side beam was made (2026-12-23, look only): the Historic American Buildings Survey photo HABS MONT,47-MEL.V,1T-5 on Wikimedia Commons, a hewn log corner close up.

## 7. Do not use

| Source | Why |
|---|---|
| **Newer Quaternius packs under "QAL"**, for example Characters - Fantasy Races and Bestiary - Dungeon Monsters Kit | The Quaternius Asset License (updated 28 August 2026) says you "can't resell or redistribute the assets themselves as assets" https://quaternius.com/license.html . Older packs are still CC0. **Read the licence on each pack's page.** |
| Mixamo | No sharing of the raw files (a project rule; not checked again). |
| **Clothes by users of MakeHuman that are AGPL 3**, for example grinsegold's hats and boots, the newsboy cap by jujube, the water boots by scailman | They come in the same packs as CC0 clothes. The licence stands in the first lines of each `.mhclo` file, `# license …`: read it there before using one (checked 2026-12-24). |
| INKXO, Low-poly FPS Arms (Rigged), on Sketchfab | CC BY-NC. Other models by the same author carry other licences. |
| Elbolilloduro, Characters PSX https://elbolilloduro.itch.io/characters-psx | "you may not re-upload this asset". A copy sits in Mesh2Motion as `psx-lowpoly`, labelled CC0. |
| Male City Zombie by Rikindle3D; LonesomeDucky PSX skeleton; Blend Swap 19157 "1st person arms rig" | Labelled as free, but the source of the mesh or animation is unclear. |
| Arms or hands taken from commercial games | Not the uploader's to license. |
| BnF Gallica scans of Doré's *London* on Wikimedia Commons | I did not check Gallica's reuse terms. Look only. |

## 8. Ask first

- **MPFB add-on code is GPL v3 or later.** It is only a tool. Do not copy the add-on into the repository. The bodies it makes are not covered by the GPL.
- **Mesh2Motion `3d-models/CC-SA`** is share-alike.
- **RancidMilk Free Character Animations** https://rancidmilk.itch.io/free-character-animations has its own terms that must be passed on, and its scripts are GPL v3. Not needed.
- **AI-generated models marked CC0** appear on Sketchfab (for example user noobozkurt). None is recommended here.
- **Itch.io asks for a tag.** Its guidelines say to "accurately tag your project if it contains materials produced by generative AI", and they name large language models (https://itch.io/docs/creators/quality-guidelines). Models that Claude builds in Blender probably count. That is my reading, so the choice belongs to the game's author.

## 9. Not opened, and limits of this check

| Page | What happened | Effect |
|---|---|---|
| https://www.blender.org/download/demo-files/ (Human Base Meshes) | 403 | CC0 was read in Blender's own repository instead, which calls it "Blender Studio's CC0 Human Base Meshes bundle". |
| Sketchfab model pages | First page opened, later ones showed a browser check | Licence, author and face count come from Sketchfab's public record for each model. |
| http://mocap.cs.cmu.edu/ | Timed out every time | Not counted. |
| Metropolitan Museum object pages | Browser check | Not counted. Its public record marks Hokusai's *Suspension Bridge on the Border of Hida and Etchū* as public domain: https://www.metmuseum.org/art/collection/search/53192 |
| National Gallery of Art, Art Institute of Chicago, Wellcome Collection pages | 403 or browser check | Not counted. |
| Smithsonian Libraries and e-rara (Leupold's 1726 book on bridge building) | Timed out, browser check | **No timber bridge construction drawing with a readable licence was found.** |

No browser check was bypassed.

- To count triangles, five of the Godot XR Tools hand .gltf files were read. No other model, animation or texture file was opened, so look at each one before you trust it.
- Small previews of the prints, and preview pictures from some pack pages, were saved in the scratch folder to look at them.
- Licences can change. Save a copy of the licence page next to each file you add, with the date.

## 10. Credit lines for CC BY items

Only needed for items you use. Add "changes were made" if you edit the model, which you will.

```
"First Person hands rigged" by David Fischer, CC BY 4.0, https://sketchfab.com/3d-models/first-person-hands-rigged-547a45535f0c4fe787948f7a7a6a88db
"First Person arms" by DJMaesen, CC BY 4.0, https://sketchfab.com/3d-models/first-person-arms-e3c42c05b22944e5839deb8e003f0987
"Rigged Low Poly FPS Hands" by hvarley, CC BY 4.0, https://sketchfab.com/3d-models/rigged-low-poly-fps-hands-c0d32b85e1ff4c4aa710d416545104b1
"Human Skeleton Rigged" by Shachar, model by momentum, CC BY 4.0, https://blendswap.com/blend/13239
"Human skeleton asset" by GPuppeteer3D, CC BY 4.0, https://sketchfab.com/3d-models/human-skeleton-asset-9bf40875ede942a9b990099b3489f683
"Grappling Hook" by Leafdroid, CC BY 4.0, https://sketchfab.com/3d-models/grappling-hook-86e25eac0bce48f8a03bacf48c4ec468
"Church Bell (PBR)" by Wicked_Vixx, CC BY 4.0, https://sketchfab.com/3d-models/church-bell-pbr-da3aadf646234afb81ca503b1cc840de
"Lantern" by Mandrake, CC BY 4.0, https://sketchfab.com/3d-models/lantern-f0b0ea89f20b4f10bb583c449ae04d9c
The 100STYLE Dataset - Ian Mason, CC BY 4.0, https://zenodo.org/record/8127870
```
