# Notes for whoever works on this next

## Where things are
- `js/title.js`: the name, the version, the public link for Share (`LIVE = false` hides the button; set it true only once the address opens for everybody) and `SAVE_ID`. Change the name there, in `index.html`, `manifest.webmanifest`, `README.md`, `tools/icons.mjs`, then remake the share picture. **Never change `SAVE_ID`** (progress lives under it).
- `js/main.js` starts everything and runs each frame. `js/game.js` is one fight: shots, props, gates, posts, aim help, difficulty, camera. `js/modes.js` holds the mission, the waves and practice.
- `js/powers.js` is the four heroes, their gifts, levels and extras. `js/forms.js` and `js/fx.js` draw the gifts. `js/actor.js` moves anyone. `js/foes.js` is the Toll and the Tollmaster.
- `js/body.js`, `js/faces.js`, `js/cast.js` draw people. `js/land.js` is the shape of the gorge (also used for footing), `js/world.js` draws it, `js/mould.js` the carved ring and ribs, `js/mats.js` surfaces and water, `js/sky.js` light and haze, `js/post.js` reflection, contact shade, sunbeams, glow and color.
- `js/ui.js` menus, `js/hud.js` fight display, `js/input.js` touch, keys and controller, `js/vr.js` headset, `js/save.js` progress.
- `game-accounts/` is the shared kit (accounts, Home Screen steps, Share). `firebase-config.js` still says PASTE_HERE, so progress stays on the device.

## How the people are made (after round 162)
- `tools/human/` holds a CC0 human base mesh (MakeHuman; keep `LICENSE.txt` beside it). `tools/human.mjs` blends it into each character (`WHO`), fits it to our bones, eyes and painted-face coordinates, and gives real heads, hands and arms.
- Clothes are still our own shapes, sculpted over that body in `tools/bake_models.mjs`. Bake one: `OUTX=1 node tools/bake_models.mjs plumbline`, then repack.
- `tools/fit.mjs` puts the finishing touches on as the bodies are packed (no re-sculpting): trouser legs parted, sleeves ended above the elbow, necks and collars moving as one, the lining of the long coat. Change it, then run `node tools/bake_models.mjs nothing_`, `tools/bake_far.mjs` and `tools/bake_light.mjs`.
- Heads carry 7 extra numbers a corner (`ex`): how it moves in a blink (3), how dark it is inside the mouth (1), how it moves when the jaw opens (3). `js/body.js` hands them to `js/faces.js`.
- Hair and lashes grow on the closed head (`solidHead`), so none grows inside the mouth.

## Story chapters (one branch for each hero)
- `js/chapters.js` holds the chapters. Each is a class made of parts (`s0`, `s1`, ...), and each part is a list of steps (`go`, `tick`, `ok`, `end`). `BRANCHES` at the bottom lists them by hero: **to add a chapter, write its class, give it a place, and put it at the end of that hero's list.** The Story screen, saves, checkpoints and end screen pick it up by themselves.
- `js/places.js` is the shape of each place (where you can stand, water, what opens). `js/scenes.js` dresses it and moves its parts. `tools/bake_places.mjs` sculpts the stone and land into `assets/place_*.json` (`node tools/bake_places.mjs mill_land`, then `node tools/bake_places.mjs pack`). A place loads when its chapter starts and is let go when you leave.
- `js/land.js` asks the current place (`AT`) for footing; with none set, it is the gorge. `js/sky.js` `TIMES` has each place's light.
- The hero is alone in a chapter: `g.heroes` holds one, so nothing may count on four.
- Saves: `cp` holds the part reached in each chapter, `done[id]` the finished ones, `last` the newest. `stage` and `done.story` are still The Toll's.
- The Toll is where the four stories meet. Second chapters wait for the owner's word.
- Tests: `chapter.mjs` (`ID=highwater|deadload|firstheat|lastfrost`, `STAGE`, `DIFF=story|hero|fault`), `vrchap.mjs` (`ID`, pretend headset), `menus.mjs` (Story screen, travel there and back, memory).

## Rules
- Original in everything. Nothing that brings another company's heroes to mind: no names, looks, places or enemies.
- No block shapes. Everything is sculpted, rounded or turned.

## Art
- `tools/bake_models.mjs`, `tools/bake_world.mjs`, `tools/bake_textures.py` write `assets/`. After either mesh bake run `tools/bake_light.mjs` (shorter triangle lists for phones and headsets). The logo is the owner's own art and is never redrawn: `tools/logo.py <original picture>` cuts it from its white page and makes `assets/logo.webp` and every icon (the original is kept outside this repo). `tools/icons.mjs share` makes the share picture with it.

## Graphics effects, and what phones and headsets get
Computers: procedural noise, normal maps, roughness maps, ambient occlusion (baked and screen-space), soft directional shadows, skin and leaf scattering, planar reflection, water caustics, fresnel rim light, volumetric fog and sunbeams, bloom.
Phones (`low`): all of these, with a smaller reflection drawn every other frame, smaller shadows, baked occlusion only, haze without the sunbeam pass, and a simpler glow. Slow phones lose picture size first, then the reflection, then the glow pass.
Headsets: four samples a pixel for smooth edges, leaves included (off with the Smoothest picture setting; `aaXR` in js/main.js, `soft` in js/vr.js), no planar reflection (the water reflects the sky), no bloom or sunbeam pass (lights keep their halos), baked occlusion only.

## Tests (Node, no browser)
`npm i gl@9.0.0-rc.10 @napi-rs/canvas three meshoptimizer` somewhere above this folder, and a display (Xvfb).
- `tools/test/story.mjs`: a stand-in player goes through the mission. `STAGE=0..3`, `DIFF=easy|hero|fault`, `MAX` seconds.
- `controls.mjs`: real touch, key and controller events (`TOUCH=0` for keys and controller; `W=390 H=844` for upright).
- `realxr.mjs`: three's own headset code drawing into a pretend headset's screen, both ways a headset can hand it over (`LAYERS=1`, `LAYERS=0`), with `UA=OculusBrowser` for a Quest's settings. Run it before every push that touches drawing: it catches a black headset.
- `vr.mjs`: a pretend headset. `surge.mjs`: waves and saving. `cost.mjs`: triangles and draw calls (`VR=1`).
- `look.mjs`, `gifts.mjs` (`HERO=0..3`), `shots.mjs`: pictures to look at.

## Not checked on real things yet
A real phone, a real controller, a real headset, and real frame rates.

## Visual rounds
- **Visual round 1:** skin: pores, roughness map, light under the skin that respects shadows, blood and bone color, on faces and arms
- **Visual round 2:** faces sculpted again: cheekbones, eyelid folds, nostrils, smile lines, finer mesh
- **Visual round 3:** hair and beards made of layered strands with their own shine, drawn only up close (js/hair.js)
- **Visual round 4:** clothes: twill, leather grain and folds that gather at elbows, waist and knees (cloth.png, hide.jpg, folds.jpg)
- **Visual round 5:** standing: weight on one leg, shifting now and then, with a way of standing for each hero; the four grouped on the title screen
- **Visual round 6:** hands with nails, knuckles and veins, flat leather straps, finer sculpting on all six bodies
- **Visual round 7:** old bronze, iron and wood worked out in the material: hammer marks, green patina, rust, grain; new shields and buckles
- **Visual round 8:** ground and rock painted again: broken slate faces, stones half sunk in silt, puddles on the paths
- **Visual round 9:** falling water in fine strands with spray where it lands, foam lines on the river, loose crumbs of rock removed
- **Visual round 10:** firs with uneven boughs, softer backlit leaves, clearer air and lighter shade; new icon and share picture
- **Visual round 11:** reflections in the pool, the river and the wet hall floor were upside down; now the cliffs, columns and lanterns stand in the water where they should
- **Visual round 12:** faces again: slimmer jaws and cheeks, real hairlines that thin out strand by strand, single hairs for brows and lashes, a short dense beard, wider clearer eyes
- **Visual round 13:** leather straps and belts swept as clean flat bands with pressed edges, sculpted ears, Cullet's hair combed into swept locks, calmer quilting on Hedgerow's coat
- **Visual round 14:** a live flame behind the enemies' glass, stitched and creased waxed cloth, proper boots with welts, laces and cuffs, and single hairs now sit on the brows and lashes
- **Visual round 15:** ivy that climbs the rock and trails from the bridge and the hall, more ferns and grass, and a fifth less to draw on phones
- **Visual round 16:** lantern light falls on the ground, the stone, the leaves and the people near it, and each lantern glows in the damp air
- **Visual round 17:** the enemies' sound is drawn as loose, broken rings of amber light with no hard edges, and lantern glow is softer
- **Visual round 18:** bare arms sculpted with muscle, elbows and wrists that join the sleeve, clean cuffs, a real coil of rope, a buttoned work shirt
- **Visual round 19:** the Tollmaster, the Bellguards and the Tollmen wear cleanly turned bells with hoops and studs, and plates that overlap like real armour
- **Visual round 20:** In the headset you now see real forearms: Millrace's bare arms, Plumbline's rolled sleeves, Cullet's long gauntlets, Hedgerow's quilted cuffs. New app icon and share picture.
- **Visual round 21:** Cullet's hair is swept locks instead of lumps, machined goggles, and Hedgerow's hat, sprig and bun remade with clean edges.
- **Visual round 22:** Every ragged cuff, hem and strap is smooth now (the bone weights did not add up to one), shoulders fold like cloth, Hedgerow has a wrapped scarf with fringes, Plumbline a clean open collar.
- **Visual round 23:** Loose stones along the river bank and path, two thousand curled fallen leaves, sticks.
- **Visual round 24:** Fir trees with fuller, softer boughs, plated bark, dead twigs and root flare.
- **Visual round 25:** Stronger evening light: warm sun, bluer shade, clearer distance, brighter shafts of sun through the mist.
- **Visual round 26:** Water that runs in threads with torn, foaming edges, a weight dome of falling lines, clearer glass, hot amber spears.
- **Visual round 27:** The Toll wear waxed hoods with rolled rims and folded cowls, draped shoulder cloaks and twisted rope belts; barrels are turned from staves with riveted hoops.
- **Visual round 28:** Cliffs with large broken faces and cracks over the fine grain; moss clings to steep rock without smearing.
- **Visual round 29:** Shade is lighter and people standing in it catch the open sky at their edges; the Toll's sound walls fade out at the ends.
- **Visual round 30:** Softer sun on skin and eyes, open sky on faces in the shade, a fuller scarf, new app icon and share picture.
- **Visual round 31:** Lighter frames on phones and headsets (fewer hidden triangles in shadows, reflections and far people); the Toll's long coats hang in upright folds.
- **Visual round 32:** Elbows bend at a point, forearms show veins, tendons and tanned skin, Millrace has a clean zipped collar, Plumbline's shirt no longer glares.
- **Visual round 33:** Millrace's braid is three plaited locks with strands and a tied tail, and the ropes are laid cord.
- **Visual round 34:** The bell hall floor is polished slate and red stone with brass inlay: a great star, rings and river lines, with true wet reflections.
- **Visual round 35:** The waterfall and the weir fall in long torn strands over a thin glassy sheet, with softer spray.
- **Visual round 36:** The river runs in long swells, with foam gathered in drifting rafts instead of specks.
- **Visual round 37:** Shoulders and sleeves roll naturally into the back and chest on every hero and enemy; belts follow the waist.
- **Visual round 37b:** The Toll's shoulder capes follow the new shoulders.
- **Visual round 38:** The Toll's long coats hang in deep pleats, and Hedgerow's coat is properly quilted with puffed diamonds and stitch lines.
- **Visual round 39:** Wildflowers grow in drifts along the path (ox-eyes, harebells, yellow stars), and moss no longer smears on steep rock.
- **Visual round 40:** Calmer, more natural eyes on every face, and Cullet's shirt has a turned-down collar.
- **Visual round 41:** Cliffs are beds of different stone: smooth pale slabs, broken dark bands and shadowed seams, tilted along the gorge.
- **Visual round 42:** Shattered glass breaks into curved, jagged slivers that are clear in the middle and bright along the edges.
- **Visual round 43:** On the title screen each hero holds a piece of their gift: a ball of river water, weightless stones, molten glass, a sapling.
- **Visual round 44:** The Tollmaster wears a torn pleated cloak and swags of real chain hung with small bells.
- **Visual round 45:** The evening sky has lit cloud banks and high wind-drawn streaks, with a cheaper version on phones.
- **Visual round 46:** Headset hands: whole thumbs on every glove, natural finger creases, and forearms whose ends sink into shadow.
- **Visual round 46b:** Headset forearms keep a solid, shaded end.
- **Visual round 47:** Hedgerow's hedge is a blackthorn: crooked forked stems, thorns, small leaves and white blossom, with a lighter build on phones.
- **Visual round 48:** Toll posts hold their stolen light in a caged lamp with a wire coil, and barrel lids are planked.
- **Visual round 49:** Hedgerow's burst raises gnarled, forking old trees with root flares.
- **Visual round 50:** The gifts held on the title screen are finer: a wobbling drop of river with a thread round it, glowing orange glass, a larger sapling.
- **Visual round 51:** Cut stone is hand-laid in uneven courses with chisel marks, broken corners and lichen; moss creeps out from the joints.
- **Visual round 52:** Moss is thousands of small star-shaped sprigs, and the paving is split slate with worn layers, chipped rims, grit and moss between.
- **Visual round 53:** Ferns taper to a point with lobed leaflets, and grass grows in tufts with folded blades and seed heads.
- **Visual round 54:** Boulders wear moss caps that follow their shape, with pale veins and lichen on the bare stone.
- **Visual round 55:** Warm light bounces off the sunlit wall into the shade, and phone subtitles stay clear of the buttons.
- **Visual round 56:** Plumbline's harness sits over the jacket, and both his shirt and Cullet's have open turned-down collars.
- **Visual round 56b:** Plumbline's shirt collar stays tucked under the jacket at the back.
- **Visual round 57:** The Toll's coats are waxed canvas: woven, creased, patched and muddy at the hem.
- **Visual round 58:** Barrels are silvered oak with rust weeping from the hoops, and fir bark is long flaking plates with lichen.
- **Visual round 59:** Leather is worked in: oiled dark, cracked at the bends and scuffed pale. Hands are matte with pores, and Millrace's straps sit flat over the shoulder.
- **Visual round 60:** Hips blend smoothly on every body, Millrace's collar tucks in and her straps go all the way round.
- **Visual round 61:** Cloth, leather, wood and bronze read their noise from a small table, so the same detail costs phones far less. Cullet's shirt stays tucked in.
- **Visual round 62:** Lantern posts are forged iron with twists and scrolls, ivy trails down the cliffs, and shaded hollows show their rock.
- **Visual round 63:** The bell hall floor carries brass bells and sprigs between its spokes, and a sliver of rock no longer hovers on the skyline.
- **Visual round 64:** Bronze has rain streaks, a thick verdigris crust and faint pitting, and the Tollmaster's bell carries a cast frieze.
- **Visual round 65:** Hedgerow's hair is brushed back from the brow and the quilted coat sits cleanly under the scarf.
- **Visual round 66:** Millrace's plait is made of hairs that follow each lock, and backlit grass no longer flares white.
- **Visual round 67:** Headsets get the same film colour as phones and desktop, and the far end of each forearm falls into shadow.
- **Visual round 68:** Cullet's Kiln throws twisted spears of molten glass, white at the point and cooling along the tail.
- **Visual round 69:** Leaves, pebbles, moss and paving stay sharp at a glancing angle.
- **Visual round 70:** The falls send rings across the pool, and a thin line of foam laps where the water meets the stone.
- **Visual round 71:** Hair tints the light it throws back, so sunlit hair no longer looks bald, hairlines feather out, and Millrace's suit has a sewn armhole.
- **Visual round 72:** Faces react: brows knit in a fight, teeth show when a hero is hit or straining, brows lift while talking, and the title line-up smiles a little.
- **Visual round 73:** Coats, the boss's robe, Hedgerow's scarf and Millrace's plait trail, swing and flutter with the body.
- **Visual round 74:** Bodies take a hit the way it came from: the trunk gives, the head and arms arrive late, and a foot steps out to catch it.
- **Visual round 75:** Water that lands throws sheets, strings and drops with lit edges; sparks are thin, tapered and cool as they fall.
- **Visual round 76:** Clothes keep what the fight leaves on them: soaked cloth, a waterline from wading, soot from fire, trail dust after a fall.
- **Visual round 77:** Fire burns hottest in the thick of it and breaks into smoke, dust and smoke catch the sun and settle softly on the ground, blasts light their own smoke.
- **Visual round 78:** Heroes talk with real mouths: the jaw opens on a dark mouth with teeth and tongue, and the lips follow the letters of the line.
- **Visual round 79:** Arms drive from the shoulder in a walk and a run, bodies lean into turns, pitch into a start and rock back to stop.
- **Visual round 80:** Flood throws spray off its crest and churns at the foot, wading kicks up real splashes, running feet lift leaves and dust.
- **Visual round 81:** The Toll's barrier is a held note made visible: gold dust gathering into the figures of a struck plate, trembling when touched.
- **Visual round 82:** People who are thrown tumble: the trunk goes first, arms and legs come after, coats stream, and they land in dust and leaves or a splash.
- **Visual round 83:** Enemies strike with their whole body: weight goes back, a foot steps in, hips turn through and the back heel lifts.
- **Visual round 84:** Heroes throw their powers with the whole body: a wind back through the shoulders, hips and weight forward on the release.
- **Visual round 85:** Jumps stretch on the way up, tuck at the top and reach for the ground; landings sink into the knees; dodges are a low, long lunge.
- **Visual round 86:** Heavy weapons pull a sheet of light through the air behind them, and a blow that lands throws splinters of light and grit.
- **Visual round 87:** The boss's slam sends out a low crown of gold grit instead of a solid ring, and every enemy blow now lands exactly when it does its damage.
- **Visual round 88:** Cullet's dome comes up molten, veined with heat, then cools to clear blown glass with seeds in it, and crazes and glows where it is struck.
- **Visual round 89:** Flying leaves are real leaves: midrib, veins, toothed edges, sun shining through; green from Hedgerow, rust and gold off the ground.
- **Visual round 90:** Shots in flight: water twists and beads, thorn seeds are ribbed husks splitting with green, lamp fire is a clot of burning oil with sparks behind it.
- **Visual round 91:** People and hair that are out of view are no longer drawn, which lightens the headset and phone in a crowded fight.
- **Visual round 92:** Anyone right against the camera thins out instead of blocking the view; captions, markers and the objective no longer overlap on phones; all four heroes fit the upright title screen.
- **Visual round 93:** Enemies wait like people: some plant the staff and lean on it, weight shifts, heads turn, and weapons sway while they look for an opening.
- **Visual round 94:** Enemies arrive in a whirl of gold grit drawn up off the ground and come together out of it, in place of a solid column of light.
- **Visual round 95:** Millrace's Weir is a standing wave: it climbs off the ground, curls over in a torn white crest, throws spray and rings outward where it is struck.
- **Visual round 96:** Plumbline's weight is heavy air: grit and leaves dragged straight down in a torn bell over a skirt of dust, in place of a purple bubble.
- **Visual round 97:** Beaten enemies burn away from the head down along a gold edge and drift off as grit on the wind, in place of sinking through the ground.
- **Visual round 98:** Barrels go up in a rolling ball that climbs and tears apart, with flame along the ground, black smoke, floating embers, tumbling stone and a ring of dust.
- **Visual round 99:** Dust from feet, falls and blows lies low, tears into wisps as it settles and carries flecks of stone, in place of round puffs.
- **Visual round 100:** Faces crease when they move: brow lines, frown lines, laugh lines, crow's feet and tightened lower lids that come and go, and a flush when they strain.
- **Visual round 101:** Millrace's Flood is a breaking wave that heaves, throws its lip forward and tears; the boss's name and health no longer sit under the hint.
- **Visual round 102:** Hedgerow's grove bursts into full leaf and sways; far off arrivals break up instead of reading as mounds; the Toll's gold dust fades close to the eye.
- **Visual round 103:** Anyone shut in Cullet's glass fights it, shoving, kicking and turning while the bubble shudders, and it bursts as a whole shell of curved plates.
- **Visual round 104:** Anyone caught in Hedgerow's roots hauls against them: they brace, heave and shove while the hold creaks over and sheds leaves, and it gives way with a scatter.
- **Visual round 105:** Millrace's rope of water winds round whoever it holds and tightens, in place of two hoops; anyone held off the ground kicks and struggles.
- **Visual round 106:** Plumbline's lift brings the loose stones up too: chips climb off the ground, circle whoever is held and drop when they are let go.
- **Visual round 107:** Damage shows on the Toll: bells and plates crack further as they weaken, light burns through the gaps, pieces break away and the boss vents steam.
- **Visual round 108:** Whoever is set alight burns: fire runs up the cloth in ragged tongues over charred patches, with smoke and sparks; Hedgerow's seeds split into leaf and Cullet's beads burst into running gobs.
- **Visual round 109:** Teammates kneel beside the fallen and pass strength across from their hands, the fallen stir and try to rise, and healing climbs round them as motes and young leaves.
- **Visual round 110:** On phones held sideways the talk box keeps to the bottom edge, clear of your hero and the fight; objective labels stay off the buttons and on the screen.
- **Visual round 111:** Millrace's Flood swells in one long rounded crest in place of pointed peaks; on phones and headsets only the nearest enemies are drawn in full detail.
- **Visual round 112:** Heroes come down from a fight: they breathe hard, lean on their knees, wipe a brow, rub a neck, and look round at each other with a smile.
- **Visual round 113:** Lamp throwers draw sparks into the horn, brace and shake as it fills, then it bucks with a tongue of flame, a ring of smoke and a wisp left at its mouth.
- **Visual round 114:** On upright phones the talk box sits above the fight instead of over it; smoke is cool grey, billows and frays as it thins.
- **Visual round 115:** Shields take a blow: they are driven back and twisted from where they were struck, bright rings run out across the bronze, and sparks skid off sideways.
- **Visual round 116:** In a headset, distances are measured from your eyes: people nearby are drawn in full, lanterns light where you are, sound comes from the right place, and a teammate standing inside your view fades out.
- **Visual round 117:** In a headset you carry your gift in your open right hand and it leaps out as you strike; forearms thin away instead of ending in a black disc. The aiming check now keeps the line clear and also checks that someone in the way is hit.
- **Visual round 118:** Hedgerow's plants up close: toothed, veined leaves that let the light through and round-petalled blossom with stamens, from fewer triangles than before. The load check now uses fixed random numbers and an average.
- **Visual round 119:** Each hero's gift lights them up: a glow from the hand on sleeve, face and hair that flares with every strike, holds steady behind a shield, and pulses when the burst is ready.
- **Visual round 120:** Heroes look at whoever is talking, turn toward them and nod; faces answer what happens: a grin after a good hit, worry when a friend goes down, wonder at a burst.
- **Visual round 121:** On tall phones the part title, its line and the talk box no longer crowd each other, and path markers keep clear of both; a running jump is a real leap, one leg reaching and one trailing, arms swinging against them.
- **Visual round 122:** Enemies never stand frozen between blows: a split stance, weight moving from foot to foot, weapon weaving, and now and then a feint. Posture only, the timing of their attacks is unchanged.
- **Visual round 123:** Splashes are water, not white paper: see-through teal sheets, dark where they bend the light, froth in the thick of them and small bright glints on the ridges.
- **Visual round 124:** Millrace's water shield stands up as one rolling, rounded wave instead of a row of points.
- **Visual round 125:** Blows fold a body: the back curls round the hit, hips go back, the weapon drops. Hedgerow's seeds take root on whoever they strike, thorny shoots closing round them and then withering; loose water drops are clear.
- **Visual round 126:** Plumbline's weight bears down on whoever it lands on: knees go, the back bows under it, then they heave themselves up again.
- **Visual round 127:** Fire has real flames: ragged tongues that whip and tear off at the tips, on burning bodies and on wreckage, in place of round puffs. Burning hands no longer turn into solid yellow.
- **Visual round 128:** Evening sky overhead, slate and violet in place of noon blue; the hint, the short messages and the target marker no longer pile up, and a marker for something off the screen has an arrow.
- **Visual round 129:** When the camera is squeezed in close, as when you look up, it slips out past the shoulder and your hero stays solid beside the view instead of breaking into dots across it.
- **Visual round 130:** A sprint looks like one: the body drives forward, arms pump further, heels come up and both feet leave the ground for longer.
- **Visual round 131:** Your own hero never breaks into dots, sideways or upright, however close the camera comes; short messages keep clear of the talk box on upright phones, and markers keep clear of the text at the top.
- **Visual round 132:** The Tollmaster's three attacks each look like themselves: an overhead slam, a flat sweep from the hip, and a raised maul with seven sparks gathering round the bell before they fly. Timing and damage are unchanged.
- **Visual round 133:** Heroes feel a blow: from the front they double over with a hand to the ribs and the other arm out, from behind the chest goes out and both arms fly wide.
- **Visual round 134:** Changing hero wakes their gift: a ring of water, weight, fire or leaves turns round the hero you become (fx.wake). The burst hint goes away once the button stops glowing.
- **Visual round 135:** People fall like people: a knee gives, hands go out for the ground, then they go loose (body.kneesGo). A dropped shield flies clear, spins on its rim and lies flat (game.platter).
- **Visual round 136:** Getting up is a real movement: from the back they sit up, squat and stand; from the front they push up on hands and knees, plant a foot and rise (Body.key/getting, RISE table).
- **Visual round 137:** Whoever helps a fallen hero gives them a hand up: the two hands meet and hold until they stand (game.pullUp, Body.grip).
- **Visual round 138:** A closing scene: the Tollmaster goes down, the great bell shudders and falls in front of all four, dust rolls out, and they turn to the quiet river (modes.fallBell, game.film/filmed). Any button skips it. Headset players keep their own view.
- **Visual round 139:** The Tollmaster gets an entrance: he forms from the light, plants his maul, and says his line in close-up (modes.entrance, Foe.cue). Any fresh button press skips it, and headset players keep their own view. Camera cuts no longer drift in zoom.
- **Visual round 140:** The mission opens on the gorge and the falls, then the four on the path (modes.opening). The far mountains now meet all the way round (there was a stepped seam above the falls) and mist lies between them instead of a dark band (sky.js).
- **Visual round 141:** Heroes keep their eyes, mouths and hair colour at a distance (assets/far.json, from tools/bake_far.mjs, run after bake_models; body.farGeo). On phones and headsets, trees and stones share the land's once-drawn shadow, about 85,000 fewer triangles a frame. The Tollmaster's close-up keeps his whole head clear of the maul.
- **Visual round 142:** A broken toll post shudders and flares, its ring of quiet bursts outward, it topples over one leg and bounces, and the river comes up from under it (Post.break/topple).
- **Visual round 143:** When a barrier of singing light opens it lets go from the top and pours down like shaken sand (uDrop in forms.note, g.dr in game.js).
- **Visual round 144:** When a fight of three or more is won, the nearest two teammates walk up and clasp hands and the others raise a fist (game.cheer/clasping/claspHands). Not more than once every 22 seconds, and it stops the moment anyone attacks.
- **Visual round 145:** Results and defeat are part of the scene: the winners stand behind their results, and when everyone falls the camera lifts slowly off them (game.lament). Bars, banners and level messages no longer cross the results, the clock stops when the mission does, and Try again skips the opening.
- **Visual round 146:** Stunned enemies look stunned: knees half gone, reeling in circles and catching themselves, weapon and shield drooping, with the ringing still circling the helmet (Body.daze, K.d in reel, lean poses). A perfect block shows it too.
- **Visual round 147:** Old growth wakes the forest floor: ferns and flowers race in a line from Hedgerow's feet, then a meadow opens round the grove, pollen rising, and it all withers together (Fm.meadow, wakeFloor/floor in powers.js).
- **Visual round 148:** The headset draws into its own screen (it was drawing onto the page, so both eyes would have been black; tools/test/realxr.mjs now proves it with three's real WebXR code), and every look is built at load (App.warm) so the first burst or guard does not stutter.
- **Visual round 149:** The headset room stays still around you: leaning really moves your eyes, a real step carries the hero with you, and turning spins you where you stand (it used to be pinned under your head every frame, which would feel queasy). Hands, pointer and orb checked in both eyes.
- **Visual round 150:** In the headset your own hands kick back and splay on a strike, brace and tremble behind a guard, jolt when you are hit, and your power lights your palms (uFire). Old growth aimed at somebody close comes up a few steps away, and leaves against your eyes thin out (Fm.airy).
- **Visual round 151:** Headset words: the top strip (boss name and health, the goal) floats above the fight instead of across faces (vr.js sheet/lift), and your hands no longer flash white when you are hit.
- **Visual round 152:** Low sun breaks through onto the shaded far bank and the pool: real pools of dappled light that fall on people (uGap in sky.js, World.gaps/gapsNear) with soft shafts, on phones and headsets too. Lamp posts thin out when the camera swings right up to one.
- **Visual round 153:** The ground answers: every blast rolls out a ring of air (World.gust, uBlow) that throws up fallen leaves, whips grass, ferns and flowers, and plants bend away from legs (World.tread, uTrd). Sunbeams no longer end in a line at the ground.
- **Visual round 154:** Cullet's dome is blown up from the ground: a molten lip climbs the wall and it cools clear behind (uFr in Fm.glass), so it no longer turns into a solid ball of lava that hides the fight.
- **Visual round 155:** Cullet's dome breaks into its own fitted plates (Fm.shatter): cracks run, the pieces fly, tumble, flash in the sun, land and fade.
- **Visual round 156:** Millrace's wall of water falls when she lets go: it drops, breaks along its foot in spray and runs out in a sheet, where it used to shrink away.
- **Visual round 157:** Hair and beards seen from a few steps away blend into soft locks (hv noise in hair.js) where they used to break into small square tiles; checked face to face in the headset view.
- **Visual round 158:** The Tollmen's eye is a living flame behind smoked glass (uEye, Body.lens): it darts to whoever they watch before the head turns, draws up and brightens as they strike, gutters when hurt or stunned. It had been drowned out into a flat gold disc.
- **Visual round 159:** Simplified Tollmen no longer have torn helmets and breastplates a few steps away: thin metal is filled in for the simple version (lof in tools/bake_models.mjs).
- **Visual round 160:** Water reflects the gorge without a live mirror: one all-round picture over the pool and one over the river, taken once at load (App.still, MAT.stillPool/stillRiver), looked up from where the water really is. Used in headsets and on phones that have dropped the mirror.
- **Visual round 161:** Plumbline's guard has weight: it presses the grass flat and throws dust when it lands, and stones drift up, hang and drop when it lets go. Kicked up leaves shrink away before they cross the view.
- **Visual round 162:** Cullet's dome cracks into plates and then into small slivers, clears away from the camera, and never flares white, so enemies stay in sight.
- **Fix, stuck joystick:** A thumb's lift is never missed now: lifts count anywhere on the page, the browser's list of fingers settles who is still down, leaving or turning the page lets everything go, and a new thumb always takes the stick. tools/test/touch.mjs checks it. Visual rounds stay paused at 162.
- **Logo and public address:** The logo is on the title screen, the loading screen, every icon and the share picture. The game is ready to load from https://blockstar21.github.io/faultborn/ (.nojekyll, full share picture address), with Share still off. Visual rounds stay paused at 162.
- **Public site:** The game is open at https://blockstar21.github.io/faultborn/. Share is on, in the top corner of the title screen, and the loading logo is whole on wide screens. Visual rounds stay paused at 162.
- **Headset edges:** Edges are smooth in the headset, leaves included: its screen is now drawn with four samples a pixel. Phones and computers draw the same picture as before. The Smoothest picture setting turns it off. Visual rounds stay paused at 162.
- **Real people:** every hero and enemy now stands on a real human body, with new faces that blink and talk, real hands, new hair and beards, and clothes that fit; a CC0 base mesh (MakeHuman), its notice in tools/human
- **People, finished:** collars lie flat, each hero has a look of their own at rest, the two older ones show their years, and the Toll come in ten builds with their own bells, wraps, bags and chimes
- **Four story chapters:** A first chapter for each hero, each in its own place: High Water (a drowned mill), Dead Load (a bridge above the clouds), First Heat (a glassworks at night) and Last Frost (a garden under snow), with a Story screen. The Toll now plays its opening lines after a checkpoint, and near people cost less to draw on phones and headsets.
- **Tidy words:** Points no longer print across somebody's words on wide screens.
- **Hands on wrists:** The short and the thin enemies keep their own arms; before, a stouter body pulled the hands away from the wrists.
- **Visual bug sweep:** Legs no longer web together at a stride; skin stays under suits, collars and sleeves; elbows close at every bend; the long coat has a clean lining; dropped weapons stay on the ground until a hand picks them up; the Tollmaster carries his mace clear of his bell; hedges look like leaves; no pepper specks on snow; mark labels keep off the aim point; friends thin out sooner when they crowd the view; the logo is bright in the headset.
- **Sweep, last one:** Held upright, a wave's title no longer prints over the boss's name and health.
- **Sweep, last one:** Held upright, a wave's title no longer prints over the boss's name and health, and what people say stays under it.
- **Hair, collars and room to see:** Hairlines and beards thin out hair by hair instead of ending in a hard line: fewer, finer, softer strands near the edge, blended by the picture's own edge smoothing on phone, computer and headset, with the skin shaded under them (js/hair.js, js/faces.js, setSoft in js/geo.js). Plumbline has a full mustache. Cloth sheets all face one way, so collar edges are clean and collar ends are closed (wind in tools/fit.mjs, ends in tools/bake_models.mjs). Millrace's stripe runs unbroken past the belt. Held upright, friends stay out of the lane between the camera and your hero and turn see-through sooner. Nobody can be left stuck behind the mill wheel.
