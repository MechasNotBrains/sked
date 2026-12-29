#:_________________________________________________________________
#  sked  |  Copyright (C) Ivan Mar (sOkam!)  |  GPL-3.0-or-later  :
#:_________________________________________________________________
# @deps std
import unittest
# @deps blender
import bpy
# @deps sked.tests
import extension


#_______________________________________
# @section Keymap: Helpers
#_____________________________
def items_find (idname :str, keymap_name :str = "Object Mode") ->list[bpy.types.KeyMapItem]:
  keymap = bpy.context.window_manager.keyconfigs.addon.keymaps.get(keymap_name)
  if keymap is None: return []
  return [item for item in keymap.keymap_items if item.idname == idname]
#___________________
def item_find (idname :str, key :str, shift :bool, ctrl :bool, alt :bool = False, keymap_name :str = "Object Mode") ->bpy.types.KeyMapItem|None:
  for item in items_find(idname, keymap_name):
    if item.type != key        : continue
    if item.shift != shift     : continue
    if item.ctrl != ctrl       : continue
    if item.alt != alt         : continue
    if item.value != "PRESS"   : continue
    return item
  return None
#___________________
def sked_items () ->list[bpy.types.KeyMapItem]:
  result = []
  for keymap in bpy.context.window_manager.keyconfigs.addon.keymaps:
    result.extend([item for item in keymap.keymap_items if item.idname.startswith("sked.")])
  return result


#_______________________________________
# @section Keymap: Grid
#_____________________________
class Grid(unittest.TestCase):
  def test_step_keys (self) ->None:
    keys = ("ONE", "TWO", "THREE", "FOUR")
    for number, key in enumerate(keys, start=1):
      for modifier, shift, ctrl in (("NONE", False, False), ("SHIFT", True, False), ("CTRL", False, True)):
        item = item_find("sked.grid_step_set", key, shift, ctrl)
        self.assertIsNotNone(item, f"{modifier}+{key}")
        self.assertEqual(item.properties.key, number)
        self.assertEqual(item.properties.modifier, modifier)

  def test_base_cycle_forward (self) ->None:
    item = item_find("sked.grid_base_cycle", "FIVE", False, False)
    self.assertIsNotNone(item)
    self.assertFalse(item.properties.backwards)

  def test_base_cycle_backwards (self) ->None:
    item = item_find("sked.grid_base_cycle", "FIVE", True, False)
    self.assertIsNotNone(item)
    self.assertTrue(item.properties.backwards)


#_______________________________________
# @section Keymap: Transform
#_____________________________
class Transform(unittest.TestCase):
  def test_translate_keys (self) ->None:
    expected = (("Q", "LEFT"), ("E", "RIGHT"), ("C", "BACK"), ("V", "FORWARD"), ("Z", "DOWN"), ("X", "UP"))
    for key, direction in expected:
      item = item_find("sked.selection_translate", key, False, False)
      self.assertIsNotNone(item, key)
      self.assertEqual(item.properties.direction, direction)

  def test_duplicate_keys (self) ->None:
    expected = (("Q", "LEFT"), ("E", "RIGHT"), ("C", "BACK"), ("V", "FORWARD"), ("Z", "DOWN"), ("X", "UP"))
    keymap   = bpy.context.window_manager.keyconfigs.addon.keymaps.get("Object Mode")
    for key, direction in expected:
      found = [item for item in keymap.keymap_items if item.idname == "sked.selection_duplicate" and item.type == key and item.alt and not item.ctrl and not item.shift]
      self.assertEqual(len(found), 1, key)
      self.assertEqual(found[0].properties.direction, direction)

  def test_resize_keys (self) ->None:
    expected = (("Q", "RIGHT", False), ("E", "RIGHT", True), ("C", "FORWARD", True), ("V", "FORWARD", False), ("Z", "UP", False), ("X", "UP", True))
    for key, direction, grow in expected:
      item = item_find("sked.selection_resize", key, True, False)
      self.assertIsNotNone(item, key)
      self.assertEqual(item.properties.direction, direction)
      self.assertEqual(item.properties.grow, grow)

  def test_rotate_keys (self) ->None:
    expected = (("Q", "YAW", False), ("E", "YAW", True), ("Z", "ROLL", False), ("X", "ROLL", True), ("C", "PITCH", False), ("V", "PITCH", True))
    for key, axis, reverse in expected:
      item = item_find("sked.selection_rotate", key, False, True)
      self.assertIsNotNone(item, key)
      self.assertEqual(item.properties.axis, axis)
      self.assertEqual(item.properties.reverse, reverse)


#_______________________________________
# @section Keymap: Camera
#_____________________________
class Camera(unittest.TestCase):
  def test_move_keys (self) ->None:
    expected = (("W", False, "FORWARD"), ("S", False, "BACK"), ("A", False, "LEFT"), ("D", False, "RIGHT"), ("SPACE", False, "UP"), ("SPACE", True, "DOWN"))
    for key, shift, direction in expected:
      item = item_find("sked.camera_move", key, shift, False)
      self.assertIsNotNone(item, key)
      self.assertEqual(item.properties.direction, direction)

  def test_search (self) ->None:
    self.assertIsNotNone(item_find("wm.search_menu", "SLASH", True, False))

  def test_look_button (self) ->None:
    self.assertIsNotNone(item_find("sked.camera_look", "RIGHTMOUSE", False, False))

  def test_scroll_wheel (self) ->None:
    self.assertTrue(item_find("sked.camera_scroll", "WHEELUPMOUSE", False, False).properties.forward)
    self.assertFalse(item_find("sked.camera_scroll", "WHEELDOWNMOUSE", False, False).properties.forward)

  def test_speed_wheel (self) ->None:
    self.assertTrue(item_find("sked.camera_speed", "WHEELUPMOUSE", True, False).properties.faster)
    self.assertFalse(item_find("sked.camera_speed", "WHEELDOWNMOUSE", True, False).properties.faster)


#_______________________________________
# @section Keymap: Group
#_____________________________
class Group(unittest.TestCase):
  def test_group (self) ->None:
    self.assertIsNotNone(item_find("sked.selection_group", "G", False, True))

  def test_ungroup (self) ->None:
    self.assertIsNotNone(item_find("sked.selection_ungroup", "G", True, True))

  def test_unlink (self) ->None:
    keymap = bpy.context.window_manager.keyconfigs.addon.keymaps.get("Object Mode")
    found  = [item for item in keymap.keymap_items if item.idname == "sked.selection_unlink" and item.type == "G" and item.alt and not item.ctrl and not item.shift]
    self.assertEqual(len(found), 1)

  def test_mirror (self) ->None:
    self.assertFalse(item_find("sked.selection_mirror", "B", False, True).properties.upright)
    keymap = bpy.context.window_manager.keyconfigs.addon.keymaps.get("Object Mode")
    found  = [item for item in keymap.keymap_items if item.idname == "sked.selection_mirror" and item.type == "B" and item.alt and not item.ctrl and not item.shift]
    self.assertEqual(len(found), 1)
    self.assertTrue(found[0].properties.upright)


#_______________________________________
# @section Keymap: Edit Mode
#_____________________________
class EditMode(unittest.TestCase):
  def test_translate (self) ->None:
    item = item_find("sked.selection_translate", "Q", False, False, False, "Mesh")
    self.assertIsNotNone(item)
    self.assertEqual(item.properties.direction, "LEFT")

  def test_rotate (self) ->None:
    self.assertIsNotNone(item_find("sked.selection_rotate", "Q", False, True, False, "Mesh"))

  def test_resize (self) ->None:
    self.assertIsNotNone(item_find("sked.selection_resize", "E", True, False, False, "Mesh"))

  def test_duplicate (self) ->None:
    self.assertIsNotNone(item_find("sked.selection_duplicate", "X", False, False, True, "Mesh"))

  def test_mirror (self) ->None:
    self.assertIsNotNone(item_find("sked.selection_mirror", "B", False, True, False, "Mesh"))

  def test_camera (self) ->None:
    self.assertIsNotNone(item_find("sked.camera_move", "W", False, False, False, "Mesh"))
    self.assertIsNotNone(item_find("sked.camera_look", "RIGHTMOUSE", False, False, False, "Mesh"))

  def test_grid (self) ->None:
    self.assertIsNotNone(item_find("sked.grid_step_set", "ONE", False, False, False, "Mesh"))

  def test_history (self) ->None:
    self.assertIsNotNone(item_find("ed.undo", "R", False, True, False, "Mesh"))

  def test_search (self) ->None:
    self.assertIsNotNone(item_find("wm.search_menu", "SLASH", True, False, False, "Mesh"))

  def test_group_stays_in_object_mode (self) ->None:
    self.assertIsNone(item_find("sked.selection_group", "G", False, True, False, "Mesh"))


#_______________________________________
# @section Keymap: History
#_____________________________
class History(unittest.TestCase):
  def test_undo (self) ->None:
    self.assertIsNotNone(item_find("ed.undo", "R", False, True))

  def test_redo (self) ->None:
    self.assertIsNotNone(item_find("ed.redo", "R", True, True))

  def test_disable_removes (self) ->None:
    extension.disable()
    try:
      self.assertIsNone(item_find("ed.undo", "R", False, True))
      self.assertIsNone(item_find("ed.redo", "R", True, True))
    finally:
      extension.enable()


#_______________________________________
# @section Keymap: Layout
#_____________________________
def preferences_get () ->bpy.types.AddonPreferences:
  return bpy.context.preferences.addons[extension.name].preferences
#___________________
class Layout(unittest.TestCase):
  def test_qwerty_keeps_key (self) ->None:
    keymap = extension.module_get().keybinds.keymap
    self.assertEqual(keymap.key_get("QWERTY", "E"), "E")

  def test_colemak_dh_moves_letters (self) ->None:
    keymap = extension.module_get().keybinds.keymap
    expected = (("Q", "Q"), ("W", "W"), ("E", "F"), ("R", "P"), ("A", "A"), ("S", "R"), ("D", "S"), ("F", "T"), ("Z", "Z"), ("X", "X"), ("C", "C"), ("V", "D"), ("B", "V"), ("G", "G"))
    for qwerty, letter in expected: self.assertEqual(keymap.key_get("COLEMAK_DH", qwerty), letter, qwerty)

  def test_colemak_dh_keeps_other_keys (self) ->None:
    keymap = extension.module_get().keybinds.keymap
    for key in ("ONE", "FIVE", "SPACE", "SLASH", "RIGHTMOUSE", "WHEELUPMOUSE"): self.assertEqual(keymap.key_get("COLEMAK_DH", key), key)

  def test_default_is_qwerty (self) ->None:
    preferences = preferences_get()
    preferences.property_unset("keyboard")
    self.assertEqual(preferences.keyboard, "QWERTY")

  def test_switch_rebinds (self) ->None:
    preferences = preferences_get()
    preferences.keyboard = "COLEMAK_DH"
    try:
      self.assertEqual(item_find("sked.selection_translate", "F", False, False).properties.direction, "RIGHT")
      self.assertIsNone(item_find("sked.selection_translate", "E", False, False))
      self.assertEqual(item_find("sked.camera_move", "R", False, False).properties.direction, "BACK")
      self.assertIsNotNone(item_find("ed.undo", "P", False, True))
    finally:
      preferences.keyboard = "QWERTY"
    self.assertEqual(item_find("sked.selection_translate", "E", False, False).properties.direction, "RIGHT")

  def test_switch_keeps_count (self) ->None:
    preferences = preferences_get()
    before = len(sked_items())
    preferences.keyboard = "COLEMAK_DH"
    try:
      self.assertEqual(len(sked_items()), before)
    finally:
      preferences.keyboard = "QWERTY"
    self.assertEqual(len(sked_items()), before)

  def test_blender_mode_default_is_off (self) ->None:
    preferences = preferences_get()
    preferences.property_unset("blender_mode")
    self.assertFalse(preferences.blender_mode)

  def test_blender_mode_disables_binds (self) ->None:
    preferences = preferences_get()
    keymap      = extension.module_get().keybinds.keymap
    preferences.blender_mode = True
    try:
      self.assertEqual([user_item.idname for _, user_item in keymap.user_items() if user_item is not None and user_item.active], [])
    finally:
      preferences.blender_mode = False

  def test_blender_mode_off_enables_binds (self) ->None:
    preferences = preferences_get()
    keymap      = extension.module_get().keybinds.keymap
    preferences.blender_mode = True
    preferences.blender_mode = False
    self.assertEqual([user_item.idname for _, user_item in keymap.user_items() if user_item is not None and not user_item.active], [])

  def test_blender_mode_keeps_count (self) ->None:
    preferences = preferences_get()
    before      = len(sked_items())
    preferences.blender_mode = True
    try:
      self.assertEqual(len(sked_items()), before)
    finally:
      preferences.blender_mode = False

  def test_register_reads_saved_blender_mode (self) ->None:
    preferences = preferences_get()
    keymap      = extension.module_get().keybinds.keymap
    preferences.blender_mode = True
    try:
      keymap.unregister()
      keymap.register()
      self.assertEqual([user_item.idname for _, user_item in keymap.user_items() if user_item is not None and user_item.active], [])
    finally:
      preferences.blender_mode = False

  def test_register_reads_saved_layout (self) ->None:
    preferences = preferences_get()
    keymap      = extension.module_get().keybinds.keymap
    preferences.keyboard = "COLEMAK_DH"
    try:
      keymap.unregister()
      keymap.register()
      self.assertIsNotNone(item_find("sked.selection_translate", "F", False, False))
      self.assertIsNone(item_find("sked.selection_translate", "E", False, False))
    finally:
      preferences.keyboard = "QWERTY"


#_______________________________________
# @section Keymap: Lifetime
#_____________________________
class Lifetime(unittest.TestCase):
  def test_disable_removes_items (self) ->None:
    extension.disable()
    try:
      self.assertEqual(sked_items(), [])
    finally:
      extension.enable()

  def test_enable_does_not_duplicate (self) ->None:
    before = len(sked_items())
    extension.disable()
    extension.enable()
    self.assertEqual(len(sked_items()), before)
