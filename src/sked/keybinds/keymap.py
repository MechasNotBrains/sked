#:_________________________________________________________________
#  sked  |  Copyright (C) Ivan Mar (sOkam!)  |  GPL-3.0-or-later  :
#:_________________________________________________________________
# @deps std
from typing import NamedTuple
# @deps blender
import bpy
# @deps sked
from .. import cfg
from .. import ids


#_______________________________________
# @section Keymap: Types
#_____________________________
class Map (NamedTuple):
  name   :str
  space  :str
  region :str
#___________________
class Bind (NamedTuple):
  keymap     :Map
  idname     :str
  key        :str
  shift      :bool = False
  ctrl       :bool = False
  alt        :bool = False
  properties :dict = {}


#_______________________________________
# @section Keymap: Configuration
#_____________________________
object_mode = Map("Object Mode", "EMPTY", "WINDOW")
edit_mesh   = Map("Mesh",        "EMPTY", "WINDOW")
#___________________
layouts = {
  "QWERTY"     : {},
  "COLEMAK_DH" : {
    "Q": "Q", "W": "W", "E": "F", "R": "P", "T": "B",   "Y": "J", "U": "L",     "I": "U",      "O": "Y", "P": "SEMI_COLON",
    "A": "A", "S": "R", "D": "S", "F": "T", "G": "G",   "H": "M", "J": "N",     "K": "E",      "L": "I", "SEMI_COLON": "O",
    "Z": "Z", "X": "X", "C": "C", "V": "D", "B": "V",   "N": "K", "M": "H", "COMMA": "COMMA", "PERIOD": "PERIOD", "SLASH": "SLASH",
  },
}
layout_items = (
  ("QWERTY",     "QWERTY",     "Default keybinds"),
  ("COLEMAK_DH", "Colemak-DH", "Default keybinds for the Colemak-DH layout"),
)
#___________________
def key_get (layout :str, key :str) ->str:
  return layouts[layout].get(key, key)
#___________________
def grid_binds (keymap :Map) ->list[Bind]:
  result = []
  for number, key in enumerate(("ONE", "TWO", "THREE", "FOUR"), start=1):
    result.append(Bind(keymap, ids.grid_step_set, key,              properties={"key": number, "modifier": "NONE"}))
    result.append(Bind(keymap, ids.grid_step_set, key, shift=True,  properties={"key": number, "modifier": "SHIFT"}))
    result.append(Bind(keymap, ids.grid_step_set, key, ctrl=True,   properties={"key": number, "modifier": "CTRL"}))
  result.append(Bind(keymap, ids.grid_base_cycle, "FIVE",             properties={"backwards": False}))
  result.append(Bind(keymap, ids.grid_base_cycle, "FIVE", shift=True, properties={"backwards": True}))
  return result
#___________________
def transform_binds (keymap :Map) ->list[Bind]:
  translations = (("Q", "LEFT"), ("E", "RIGHT"), ("C", "BACK"), ("V", "FORWARD"), ("Z", "DOWN"), ("X", "UP"))
  rotations    = (("Q", "YAW", False), ("E", "YAW", True), ("Z", "ROLL", False), ("X", "ROLL", True), ("C", "PITCH", False), ("V", "PITCH", True))
  result       = [Bind(keymap, ids.selection_translate, key, properties={"direction": direction}) for key, direction in translations]
  result      += [Bind(keymap, ids.selection_rotate, key, ctrl=True, properties={"axis": axis, "reverse": reverse}) for key, axis, reverse in rotations]
  resizes      = (("Q", "RIGHT", False), ("E", "RIGHT", True), ("C", "FORWARD", True), ("V", "FORWARD", False), ("Z", "UP", False), ("X", "UP", True))
  result      += [Bind(keymap, ids.selection_resize, key, shift=True, properties={"direction": direction, "grow": grow}) for key, direction, grow in resizes]
  result      += [Bind(keymap, ids.selection_duplicate, key, alt=True, properties={"direction": direction}) for key, direction in translations]
  return result
#___________________
def mirror_binds (keymap :Map) ->list[Bind]:
  return [
    Bind(keymap, ids.selection_mirror, "B", ctrl=True, properties={"upright": False}),
    Bind(keymap, ids.selection_mirror, "B", alt=True,  properties={"upright": True}),
  ]
#___________________
def history_binds (keymap :Map) ->list[Bind]:
  return [
    Bind(keymap, "ed.undo", "R", ctrl=True),
    Bind(keymap, "ed.redo", "R", ctrl=True, shift=True),
  ]
#___________________
def camera_binds (keymap :Map) ->list[Bind]:
  moves  = (("W", False, "FORWARD"), ("S", False, "BACK"), ("A", False, "LEFT"), ("D", False, "RIGHT"), ("SPACE", False, "UP"), ("SPACE", True, "DOWN"))
  result = [Bind(keymap, ids.camera_move, key, shift=shift, properties={"direction": direction}) for key, shift, direction in moves]
  result.append(Bind(keymap, "wm.search_menu", "SLASH", shift=True))
  result.append(Bind(keymap, ids.camera_look,   "RIGHTMOUSE"))
  result.append(Bind(keymap, ids.camera_scroll, "WHEELUPMOUSE",               properties={"forward": True}))
  result.append(Bind(keymap, ids.camera_scroll, "WHEELDOWNMOUSE",             properties={"forward": False}))
  result.append(Bind(keymap, ids.camera_speed,  "WHEELUPMOUSE",   shift=True, properties={"faster": True}))
  result.append(Bind(keymap, ids.camera_speed,  "WHEELDOWNMOUSE", shift=True, properties={"faster": False}))
  return result
#___________________
def group_binds (keymap :Map) ->list[Bind]:
  return [
    Bind(keymap, ids.selection_group,   "G", ctrl=True),
    Bind(keymap, ids.selection_ungroup, "G", ctrl=True, shift=True),
    Bind(keymap, ids.selection_unlink,  "G", alt=True),
  ]
#___________________
def mode_binds (keymap :Map) ->list[Bind]:
  return grid_binds(keymap) + transform_binds(keymap) + mirror_binds(keymap) + history_binds(keymap) + camera_binds(keymap)
#___________________
def binds () ->list[Bind]:
  return mode_binds(object_mode) + group_binds(object_mode) + mode_binds(edit_mesh)


#_______________________________________
# @section Keymap: Registration
#_____________________________
registered :list[tuple[bpy.types.KeyMap, bpy.types.KeyMapItem]] = []
#___________________
def bind_add (keyconfig :bpy.types.KeyConfig, bind :Bind, layout :str) ->None:
  keymap = keyconfig.keymaps.new(name=bind.keymap.name, space_type=bind.keymap.space, region_type=bind.keymap.region)
  item   = keymap.keymap_items.new(bind.idname, key_get(layout, bind.key), "PRESS", shift=bind.shift, ctrl=bind.ctrl, alt=bind.alt, repeat=False)
  for name, value in bind.properties.items(): setattr(item.properties, name, value)
  registered.append((keymap, item))
#___________________
def layout_get () ->str:
  addon = bpy.context.preferences.addons.get(cfg.module)
  if addon is None or addon.preferences is None: return "QWERTY"
  return addon.preferences.keyboard
#___________________
def register () ->None:
  keyconfig = bpy.context.window_manager.keyconfigs.addon
  if keyconfig is None: return
  layout = layout_get()
  for bind in binds(): bind_add(keyconfig, bind, layout)
  bpy.context.window_manager.keyconfigs.update()
#___________________
def active_set (active :bool) ->None:
  for _, user_item in user_items():
    if user_item is None: continue
    user_item.active = active
#___________________
def unregister () ->None:
  for keymap, item in registered: keymap.keymap_items.remove(item)
  registered.clear()


#_______________________________________
# @section Keymap: User Configuration
#_____________________________
def user_item (keymap :bpy.types.KeyMap, item :bpy.types.KeyMapItem) ->tuple[bpy.types.KeyMap|None, bpy.types.KeyMapItem|None]:
  user_keymap = bpy.context.window_manager.keyconfigs.user.keymaps.get(keymap.name)
  if user_keymap is None: return (None, None)
  return (user_keymap, user_keymap.keymap_items.find_match(keymap, item))
#___________________
def user_items () ->list[tuple[bpy.types.KeyMap|None, bpy.types.KeyMapItem|None]]:
  return [user_item(keymap, item) for keymap, item in registered]
