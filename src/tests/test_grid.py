#:_________________________________________________________________
#  sked  |  Copyright (C) Ivan Mar (sOkam!)  |  GPL-3.0-or-later  :
#:_________________________________________________________________
# @deps std
import unittest
# @deps blender
import bpy
# @deps sked.tests
import extension


class StepForKey(unittest.TestCase):
  def test_none_divides_base (self) ->None:
    grid = extension.module_get().grid
    self.assertEqual([grid.step_for_key(64, key, "NONE") for key in range(1, 5)], [8, 16, 32, 64])

  def test_none_rounds_half_away_from_zero (self) ->None:
    grid = extension.module_get().grid
    self.assertEqual(grid.step_for_key(100, 1, "NONE"), 13)
    self.assertEqual(grid.step_for_key(54, 2, "NONE"), 14)

  def test_none_never_below_one (self) ->None:
    grid = extension.module_get().grid
    self.assertEqual(grid.step_for_key(4, 1, "NONE"), 1)
    self.assertEqual(grid.step_for_key(1, 1, "NONE"), 1)

  def test_shift_is_key_index (self) ->None:
    grid = extension.module_get().grid
    self.assertEqual([grid.step_for_key(64, key, "SHIFT") for key in range(1, 5)], [1, 2, 3, 4])

  def test_ctrl_multiplies_base (self) ->None:
    grid = extension.module_get().grid
    self.assertEqual([grid.step_for_key(64, key, "CTRL") for key in range(1, 5)], [128, 256, 512, 1024])


class PickNext(unittest.TestCase):
  def test_forward (self) ->None:
    grid = extension.module_get().grid
    self.assertEqual(grid.pick_next(1, False), 2)

  def test_forward_wraps (self) ->None:
    grid = extension.module_get().grid
    self.assertEqual(grid.pick_next(len(grid.bases) - 1, False), 0)

  def test_backward (self) ->None:
    grid = extension.module_get().grid
    self.assertEqual(grid.pick_next(2, True), 1)

  def test_backward_wraps (self) ->None:
    grid = extension.module_get().grid
    self.assertEqual(grid.pick_next(0, True), len(grid.bases) - 1)

  def test_pick_past_last_is_clamped (self) ->None:
    grid = extension.module_get().grid
    self.assertEqual(grid.pick_next(99, False), 0)


def views_get () ->list[bpy.types.SpaceView3D]:
  return [space for screen in bpy.data.screens for area in screen.areas for space in area.spaces if space.type == "VIEW_3D"]


class Settings(unittest.TestCase):
  def setUp (self) ->None:
    bpy.context.scene.sked.grid_pick = 3
    bpy.context.scene.sked.grid_step = 64

  def test_bases (self) ->None:
    grid = extension.module_get().grid
    self.assertEqual(grid.bases, (40, 44, 54, 64, 100))

  def test_step_change_updates_view_grid (self) ->None:
    bpy.context.scene.sked.grid_step = 32
    for space in views_get(): self.assertEqual(space.overlay.grid_scale, 32)

  def test_scene_sync_restores_view_grid (self) ->None:
    for space in views_get(): space.overlay.grid_scale = 1
    extension.module_get().grid.scene_sync(bpy.context.scene)
    for space in views_get(): self.assertEqual(space.overlay.grid_scale, 64)

  def test_syncs_on_file_load (self) ->None:
    grid = extension.module_get().grid
    self.assertIn(grid.load_sync, bpy.app.handlers.load_post)

  def test_disable_stops_file_load_sync (self) ->None:
    extension.disable()
    try:
      names = [handler.__name__ for handler in bpy.app.handlers.load_post]
      self.assertNotIn("load_sync", names)
    finally:
      extension.enable()

  def test_default_pick (self) ->None:
    scene = bpy.data.scenes.new("sked_default_pick")
    try:
      self.assertEqual(scene.sked.grid_pick, 3)
      self.assertEqual(scene.sked.grid_step, 64)
    finally:
      bpy.data.scenes.remove(scene)

  def test_step_set_operator (self) ->None:
    bpy.ops.sked.grid_step_set(key=2, modifier="NONE")
    self.assertEqual(bpy.context.scene.sked.grid_step, 16)
    bpy.ops.sked.grid_step_set(key=3, modifier="SHIFT")
    self.assertEqual(bpy.context.scene.sked.grid_step, 3)
    bpy.ops.sked.grid_step_set(key=1, modifier="CTRL")
    self.assertEqual(bpy.context.scene.sked.grid_step, 128)

  def test_base_cycle_operator (self) ->None:
    bpy.ops.sked.grid_base_cycle(backwards=False)
    self.assertEqual(bpy.context.scene.sked.grid_pick, 4)
    self.assertEqual(bpy.context.scene.sked.grid_step, 100)
    bpy.ops.sked.grid_base_cycle(backwards=True)
    self.assertEqual(bpy.context.scene.sked.grid_pick, 3)
    self.assertEqual(bpy.context.scene.sked.grid_step, 64)

  def test_step_set_updates_view_grid (self) ->None:
    bpy.ops.sked.grid_step_set(key=2, modifier="NONE")
    spaces = [space for screen in bpy.data.screens for area in screen.areas for space in area.spaces if space.type == "VIEW_3D"]
    self.assertTrue(len(spaces) > 0)
    for space in spaces:
      self.assertEqual(space.overlay.grid_scale, 16)

  def test_step_set_uses_picked_base (self) ->None:
    bpy.ops.sked.grid_base_cycle(backwards=True)
    bpy.ops.sked.grid_step_set(key=4, modifier="NONE")
    self.assertEqual(bpy.context.scene.sked.grid_step, 54)
