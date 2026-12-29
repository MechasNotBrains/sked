#:_________________________________________________________________
#  sked  |  Copyright (C) Ivan Mar (sOkam!)  |  GPL-3.0-or-later  :
#:_________________________________________________________________
# @deps std
import types
import unittest
# @deps blender
import bpy
# @deps sked.tests
import extension


class LayoutRecord:
  def __init__ (self, record :list) ->None:
    self.record = record
  def row (self, **_options) ->"LayoutRecord":
    return self
  def column (self, **_options) ->"LayoutRecord":
    return self
  def separator (self, **_options) ->None:
    pass
  def label (self, text :str = "", **_options) ->None:
    self.record.append(("label", text))
  def prop (self, owner, name :str, **_options) ->None:
    self.record.append(("prop", owner, name))
  def operator (self, idname :str, **_options) ->types.SimpleNamespace:
    result = types.SimpleNamespace()
    self.record.append(("operator", idname, result))
    return result


def sidebar_draw () ->list:
  record  = []
  sidebar = extension.module_get().ui.panel.Sidebar
  sidebar.draw(types.SimpleNamespace(layout=LayoutRecord(record)), bpy.context)
  return record


def props_get (record :list) ->list[tuple]:
  return [(entry[1], entry[2]) for entry in record if entry[0] == "prop"]


class Sidebar(unittest.TestCase):
  def test_registered (self) ->None:
    self.assertTrue(hasattr(bpy.types, "SKED_PT_sidebar"))

  def test_hello_panel_removed (self) ->None:
    self.assertFalse(hasattr(bpy.types, "SKED_PT_HelloPanel"))

  def test_override_operator_removed (self) ->None:
    self.assertFalse(hasattr(bpy.types, "SKED_OT_keybinds_override"))

  def test_placement (self) ->None:
    sidebar = bpy.types.SKED_PT_sidebar
    self.assertEqual(sidebar.bl_space_type, "VIEW_3D")
    self.assertEqual(sidebar.bl_region_type, "UI")
    self.assertEqual(sidebar.bl_category, "Sked")

  def test_draws_grid_step (self) ->None:
    self.assertIn((bpy.context.scene.sked, "grid_step"), props_get(sidebar_draw()))

  def test_draws_grid_base (self) ->None:
    scene     = bpy.context.scene
    held      = scene.sked.grid_pick
    scene.sked.grid_pick = 1
    try:
      self.assertIn(("label", "Grid Base: 44"), [entry for entry in sidebar_draw() if entry[0] == "label"])
    finally:
      scene.sked.grid_pick = held

  def test_draws_grid_base_cycle (self) ->None:
    cycles = [entry[2] for entry in sidebar_draw() if entry[0] == "operator" and entry[1] == "sked.grid_base_cycle"]
    self.assertEqual([cycle.backwards for cycle in cycles], [True, False])

  def test_draws_preferences (self) ->None:
    preferences = bpy.context.preferences.addons[extension.name].preferences
    props       = props_get(sidebar_draw())
    for name in ("blender_mode", "rotate_step", "move_speed"):
      self.assertIn((preferences, name), props)