# English street asset pack

696 low-poly models for GTW's English towns and countryside, generated in
Blender by the scripts in `assets/blender/` (`pip install bpy`, then from the
repo root `python3 assets/blender/<script>.py assets --render`).

| Folder | Models | Script | Contents |
| --- | --- | --- | --- |
| `vehicles/` | 20 | `england_pack.py` | hatchbacks, saloons, SUVs, black cab, police car, vans, ambulance, double-decker and single-decker bus |
| `vehicles2/` | 66 | `england_vehicles2.py` | lorries, fire engine, coach, tractor, milk float, camper, motorbike, bicycle, trains, tram, tube carriage, wrecks, boats, hot air balloon |
| `props/` | 36 | `england_pack.py` | red phone box, post box, bollards, bus stop and shelter, lamp posts, Belisha beacon, traffic light, signs, bins, bench |
| `street2/` | 169 | `england_street2.py` | more road signs, road markings, crossings, utilities, market stalls, monuments, railway and building-site items, road and pavement tiles, gameplay pickups, barriers, crates and containers |
| `buildings/` | 86 | `england_buildings.py` | terraces, semis, cottages, flats, pub, shops, church, school, stations, mill, barn, walls and fences, bridges, viaduct, pier, stadium stand, pylon, wind turbine, cathedral, town hall, office tower |
| `nature/` | 171 | `england_nature.py` | trees, hedges, shrubs, flowers, countryside walls and gates, playground, garden, farmland, coast, moorland, farm animals and wildlife |
| `people/` | 12 | `england_pack.py` | jointed pedestrians |
| `people2/` | 136 | `england_people2.py` | 109 more pedestrians (trades, uniforms, children, player characters, police, criminals, zombies) and 27 animals |

Format: GLB, metres, +Y up, front towards -Z (the `carmesh.rs` frame), origin
on the ground under the centre, flat-colour materials, no textures.
Vehicle wheels are separate child nodes (`wheel fl/fr/rl/rr`) with the origin
on the axle. People are rigid pieces parented at hip, knee, shoulder, elbow
and neck with the same node names throughout (the layout `src/avatar.rs`
animates); four-legged animals have head, tail and leg nodes.
`manifest.json` lists every file with its size, triangle count and node names.

Status: models only. Nothing in the game loads them yet; `src/tiles3d.rs`
already decodes GLB, so the next step is a loader that turns these into
`MeshVertex` instances for traffic, crowds, street furniture and scenery.
All designs, shop names and signs are generic or invented: no real brands,
liveries or number plates. Dimensions are typical values, not surveyed.

Review status: the first 384 models were checked on preview sheets. The second pass (about 315 more) was built quickly and mostly not inspected close up, so expect some misplaced details there; each script lists its builders by name.

Known rough edges: boats sit with the hull bottom at the origin (sink them to
the waterline), small sign pictograms are crude, a few buildings exceed
1,500 triangles (the shop row is about 4,800), and the wheelchair user and
busker are posed statics.

![vehicles](preview_vehicles.jpg)
![more vehicles](preview_vehicles2.jpg)
![props](preview_props.jpg)
![street furniture](preview_street2.jpg)
![buildings](preview_buildings.jpg)
![nature](preview_nature.jpg)
![people](preview_people.jpg)
![more people and animals](preview_people2.jpg)
