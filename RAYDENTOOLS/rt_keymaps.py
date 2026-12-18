"""RAYDENTOOLS keymaps.

Registered automatically by the addon (see __init__.py). Can also be run
directly from Blender's Text Editor (Run Script) to (re)apply the bindings.

Bindings are added to the addon keyconfig in the "3D View" keymap and are
skipped if an identical binding already exists there.

Any other binding on the same key combination (default Blender bindings
included) in the 3D View keymaps, and in the mode keymaps that take priority
over "3D View" in the viewport, is disabled while the addon is enabled and
re-enabled when it is disabled (looked up fresh by key combination, since
Blender rebuilds the user keyconfig and invalidates stored references).
"""
import bpy

KEYMAP_NAME = "3D View"
SPACE_TYPE = "VIEW_3D"

# (operator idname, key, shift, ctrl, alt, operator properties)
# alt == Option on macOS
KEYMAP_ITEMS = (
    ("view3d.rt_utility_actions",     "F", True, False, False, {}),
    ("view3d.rt_manipulation_modes",  "D", True, False, False, {}),
    ("view3d.rt_origin_actions",      "A", True, False, False, {}),
    ("view3d.rt_cursor_actions",      "S", True, False, False, {}),
    ("view3d.rt_selections",          "W", True, False, False, {}),
    ("view3d.rt_view_options",        "V", True, False, False, {}),

    ("view3d.rt_set_normals",         "N", True, False, True, {}),
    ("view3d.rt_unparent",            "U", True, False, True, {}),
    ("view3d.rt_parent",              "P", True, False, True, {}),

    ("view3d.view_selected",          "MIDDLEMOUSE", False, False, True, {}),

    ("wm.call_menu_pie", "X", True, False, False, {"name": "VIEW3D_MT_pivot_pie"}),
    ("wm.call_menu_pie", "Z", True, False, False, {"name": "VIEW3D_MT_orientations_pie"}),
    ("wm.call_menu_pie", "C", True, False, False, {"name": "VIEW3D_MT_snap_pie"}),
)

# Keymaps checked for conflicting bindings. Mode keymaps (Object Mode, Mesh...)
# are handled before "3D View", so a clash there would block our binding.
CONFLICT_KEYMAPS = (
    "3D View",
    "3D View Generic",
    "Object Mode",
    "Mesh",
    "Curve",
    "Curves",
    "Armature",
    "Pose",
    "Metaball",
    "Lattice",
    "Font",
    "Particle",
    "Grease Pencil",
)

_addon_keymaps = []


def _mod_matches(value, wanted):
    # value is 1/0, or -1 (KM_ANY) which matches either
    return value == -1 or bool(value) == wanted


def _props_match(kmi, props):
    if not props:
        return True
    kp = kmi.properties
    if kp is None:
        return False
    return all(getattr(kp, k, None) == v for k, v in props.items())


def _conflicts(kmi, idname, key, shift, ctrl, alt, props):
    if kmi.type != key:
        return False
    if kmi.idname == idname and _props_match(kmi, props):
        return False  # this is our binding (or the user's copy of it)
    if kmi.key_modifier != 'NONE':
        return False
    if kmi.any:
        return True
    return (_mod_matches(kmi.shift, shift) and _mod_matches(kmi.ctrl, ctrl)
            and _mod_matches(kmi.alt, alt) and _mod_matches(kmi.oskey, False))


def disable_conflicts():
    """Disable other bindings on our key combinations in the user keyconfig.

    Returns None when done, or a retry interval while the user keyconfig is
    not ready yet (addons register before it is built at startup).
    """
    kc = bpy.context.window_manager.keyconfigs.user
    if kc is None or kc.keymaps.get(KEYMAP_NAME) is None:
        return 0.5
    for km_name, kmi in _iter_conflicts(kc):
        if kmi.active:
            kmi.active = False
            print(f"RAYDENTOOLS: disabled '{kmi.idname}' "
                  f"({kmi.to_string()}) in '{km_name}'")
    return None


def _iter_conflicts(kc):
    for km_name in CONFLICT_KEYMAPS:
        km = kc.keymaps.get(km_name)
        if km is None:
            continue
        for kmi in km.keymap_items:
            if any(_conflicts(kmi, *item) for item in KEYMAP_ITEMS):
                yield km_name, kmi


def restore_conflicts():
    """Re-enable every binding on our key combinations that is switched off."""
    kc = bpy.context.window_manager.keyconfigs.user
    if kc is None:
        return
    for km_name, kmi in _iter_conflicts(kc):
        if not kmi.active:
            kmi.active = True
            print(f"RAYDENTOOLS: re-enabled '{kmi.idname}' "
                  f"({kmi.to_string()}) in '{km_name}'")


def _matches(kmi, idname, key, shift, ctrl, alt, props):
    return (kmi.idname == idname and kmi.type == key and kmi.value == 'PRESS'
            and bool(kmi.shift) == shift and bool(kmi.ctrl) == ctrl
            and bool(kmi.alt) == alt and not kmi.oskey
            and _props_match(kmi, props))


def register():
    kc = bpy.context.window_manager.keyconfigs.addon
    if kc is None:  # background mode
        return
    km = kc.keymaps.new(name=KEYMAP_NAME, space_type=SPACE_TYPE)
    for item in KEYMAP_ITEMS:
        idname, key, shift, ctrl, alt, props = item
        existing = next((k for k in km.keymap_items
                         if _matches(k, *item)), None)
        if existing is not None:
            existing.active = True
            _addon_keymaps.append((km, existing))
            continue
        kmi = km.keymap_items.new(idname, key, 'PRESS',
                                  shift=shift, ctrl=ctrl, alt=alt)
        for k, v in props.items():
            setattr(kmi.properties, k, v)
        _addon_keymaps.append((km, kmi))

    if bpy.app.timers.is_registered(disable_conflicts):
        bpy.app.timers.unregister(disable_conflicts)
    bpy.app.timers.register(disable_conflicts, first_interval=0.1)


def unregister():
    if bpy.app.timers.is_registered(disable_conflicts):
        bpy.app.timers.unregister(disable_conflicts)
    restore_conflicts()
    for km, kmi in _addon_keymaps:
        try:
            km.keymap_items.remove(kmi)
        except (ReferenceError, RuntimeError):
            pass
    _addon_keymaps.clear()


if __name__ == "__main__":
    register()
    print("RAYDENTOOLS keymaps applied:", len(_addon_keymaps))
