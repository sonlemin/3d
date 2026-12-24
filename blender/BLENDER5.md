# Blender 5: calls that no longer work

About nine of ten first failures of AI-written Blender scripts are calls from older versions ([3DCodeBench](https://arxiv.org/html/2606.01057v1), May 2026). Each row was tried on Blender 5.2.6 and 5.3.1 on 2026-12-22. When unsure, look a call up in the API docs of your version before you write it.

| Written from memory | Write this |
|---|---|
| `mesh.use_auto_smooth`, `auto_smooth_angle` | `kit.crisp(item)`, or `mesh.shade_smooth(); mesh.set_sharp_from_angle(angle=math.radians(32))` |
| `mesh.calc_normals()`, `calc_normals_split()` | leave out; read `mesh.corner_normals` |
| `bpy.ops.object.x({'object': o})` | `with bpy.context.temp_override(object=o, active_object=o, selected_objects=[o], selected_editable_objects=[o]):` |
| Principled inputs `Specular`, `Emission`, `Subsurface`, `Transmission` | `Specular IOR Level`, `Emission Color`, `Subsurface Weight`, `Transmission Weight` (here: only `kit.material`) |
| engine `'BLENDER_EEVEE_NEXT'` | `'BLENDER_EEVEE'` |
| `eevee.use_bloom`, `use_gtao`, `use_ssr`, `material.shadow_method` | leave out |
| `scene.node_tree` | `scene.compositing_node_group` |
| `action.fcurves`, `action.groups` | the snippet below |
| boolean solver `'FAST'` | `'MANIFOLD'`, `'EXACT'` or `'FLOAT'` (here: `kit.cut`) |
| `bmesh.ops.create_cone(diameter1=)`, `create_uvsphere(diameter=)`, `bevel(vertex_only=)` | `radius1=`, `radius=`, `affect='EDGES'` |
| `edge.bevel_weight`, `edge.crease` | the mesh attributes `bevel_weight_edge`, `crease_edge` |
| `armature.layers` | `armature.collections` |
| Geometry Nodes input `mod["Socket_1"] = v` | 5.2 and newer: `mod.properties.inputs.Socket_1.value = v` |
| `import_scene.obj`, `export_scene.obj`, `export_mesh.stl` | `wm.obj_import`, `wm.obj_export`, `wm.stl_export` |

```python
from bpy_extras import anim_utils
bag = anim_utils.action_get_channelbag_for_slot(action, item.animation_data.action_slot)
curves = bag.fcurves if bag else []
```

Three traps that make no noise:
- **A script that crashed still ends with "success"** unless `--python-exit-code 1` stands before `--python`.
- Exporting with modifiers applied deletes shape keys without a word. Apply the modifiers first, then add the keys.
- An object with hidden selection is left out of an export. `kit.export` makes all of them selectable first.
- **A 3D view saved as `RENDERED` opens as plain gray `SOLID`:** Blender changes it when it loads a file. `MATERIAL` with `use_scene_lights` and `use_scene_world` stays, is drawn by the same engine and shows the compositor too (`give()` in `make/film.py`). Look at such a file in a real window, on a virtual screen (`xvfb-run`); a background Blender does not show the fault.

In Godot: `walk-loop` arrives as `walk` and loops. Names that end in `col`, `convcol`, `colonly`, `rigid`, `occ`, `navmesh`, `wheel` or `vehicle` after a `-` or `_` turn into something else there, even with a number behind (`cart_wheel_01`). The names in `assets.json` are safe; choose others with care.
