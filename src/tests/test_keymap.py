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
def items_find (idname :str) ->list[bpy.types.KeyMapItem]:
  keymap = bpy.context.window_manager.keyconfigs.addon.keymaps.get("Object Mode")
  if keymap is None: return []
  return [item for item in keymap.keymap_items if item.idname == idname]
#___________________
def item_find (idname :str, key :str, shift :bool, ctrl :bool, alt :bool = False) ->bpy.types.KeyMapItem|None:
  for item in items_find(idname):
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
    expected = (("Q", "LEFT"), ("F", "RIGHT"), ("C", "BACK"), ("D", "FORWARD"), ("Z", "DOWN"), ("X", "UP"))
    for key, direction in expected:
      item = item_find("sked.selection_translate", key, False, False)
      self.assertIsNotNone(item, key)
      self.assertEqual(item.properties.direction, direction)

  def test_duplicate_keys (self) ->None:
    expected = (("Q", "LEFT"), ("F", "RIGHT"), ("C", "BACK"), ("D", "FORWARD"), ("Z", "DOWN"), ("X", "UP"))
    keymap   = bpy.context.window_manager.keyconfigs.addon.keymaps.get("Object Mode")
    for key, direction in expected:
      found = [item for item in keymap.keymap_items if item.idname == "sked.selection_duplicate" and item.type == key and item.alt and not item.ctrl and not item.shift]
      self.assertEqual(len(found), 1, key)
      self.assertEqual(found[0].properties.direction, direction)

  def test_resize_keys (self) ->None:
    expected = (("Q", "RIGHT", False), ("F", "RIGHT", True), ("C", "FORWARD", True), ("D", "FORWARD", False), ("Z", "UP", False), ("X", "UP", True))
    for key, direction, grow in expected:
      item = item_find("sked.selection_resize", key, True, False)
      self.assertIsNotNone(item, key)
      self.assertEqual(item.properties.direction, direction)
      self.assertEqual(item.properties.grow, grow)

  def test_rotate_keys (self) ->None:
    expected = (("Q", "YAW", False), ("F", "YAW", True), ("Z", "ROLL", False), ("X", "ROLL", True), ("C", "PITCH", False), ("D", "PITCH", True))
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
    expected = (("W", False, "FORWARD"), ("R", False, "BACK"), ("A", False, "LEFT"), ("S", False, "RIGHT"), ("SPACE", False, "UP"), ("SPACE", True, "DOWN"))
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
    self.assertFalse(item_find("sked.selection_mirror", "V", False, True).properties.upright)
    keymap = bpy.context.window_manager.keyconfigs.addon.keymaps.get("Object Mode")
    found  = [item for item in keymap.keymap_items if item.idname == "sked.selection_mirror" and item.type == "V" and item.alt and not item.ctrl and not item.shift]
    self.assertEqual(len(found), 1)
    self.assertTrue(found[0].properties.upright)


#_______________________________________
# @section Keymap: History
#_____________________________
class History(unittest.TestCase):
  def test_undo (self) ->None:
    self.assertIsNotNone(item_find("ed.undo", "P", False, True))

  def test_redo (self) ->None:
    self.assertIsNotNone(item_find("ed.redo", "P", True, True))

  def test_disable_removes (self) ->None:
    extension.disable()
    try:
      self.assertIsNone(item_find("ed.undo", "P", False, True))
      self.assertIsNone(item_find("ed.redo", "P", True, True))
    finally:
      extension.enable()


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
