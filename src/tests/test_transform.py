#:_________________________________________________________________
#  sked  |  Copyright (C) Ivan Mar (sOkam!)  |  GPL-3.0-or-later  :
#:_________________________________________________________________
# @deps std
import math
import unittest
# @deps blender
import bpy
import numpy
from mathutils import Euler, Matrix, Quaternion, Vector
# @deps sked.tests
import extension


#_______________________________________
# @section Transform: Helpers
#_____________________________
def box_create (name :str, location :tuple[float, float, float]) ->bpy.types.Object:
  return extension.module_get().scene.box_create(bpy.context.scene, name, location, 8)
#___________________
def objects_clear () ->None:
  for entry in list(bpy.data.objects):
    if not entry.name.startswith("sked_"): continue
    bpy.data.objects.remove(entry)
#___________________
def vector_assert (test :unittest.TestCase, value :Vector, expected :tuple[float, float, float]) ->None:
  for axis in range(3): test.assertAlmostEqual(value[axis], expected[axis], places=5)
#___________________
def bounds_assert (test :unittest.TestCase, entry :bpy.types.Object, lowest :tuple[float, float, float], highest :tuple[float, float, float]) ->None:
  found_lowest, found_highest = extension.module_get().scene.bounds_world(entry)
  vector_assert(test, found_lowest,  lowest)
  vector_assert(test, found_highest, highest)
#___________________
def exact_bounds_assert (test :unittest.TestCase, entry :bpy.types.Object, lowest :tuple[float, float, float], highest :tuple[float, float, float]) ->None:
  sked     = extension.module_get()
  exact    = sked.transform.exact_get(entry)
  vertices = [(exact @ numpy.array((*vertex, 1.0)))[0:3] for vertex in sked.scene.vertices_local(entry)]
  vector_assert(test, numpy.min(vertices, axis=0), lowest)
  vector_assert(test, numpy.max(vertices, axis=0), highest)
#___________________
def exact_position_get (entry :bpy.types.Object, holder :bpy.types.Object) ->numpy.ndarray:
  sked = extension.module_get()
  return (sked.transform.exact_get(holder) @ sked.scene.relative_get(entry, holder))[0:3, 3]
#___________________
def preferences_get () ->bpy.types.AddonPreferences:
  return bpy.context.preferences.addons[extension.name].preferences


#_______________________________________
# @section Transform: Axis
#_____________________________
class AxisNearest(unittest.TestCase):
  def test_positive_x (self) ->None:
    transform = extension.module_get().transform
    vector_assert(self, transform.axis_nearest(Vector((0.9, 0.1, 0))), (1, 0, 0))

  def test_negative_y (self) ->None:
    transform = extension.module_get().transform
    vector_assert(self, transform.axis_nearest(Vector((-0.2, -0.8, 0))), (0, -1, 0))

  def test_tie_prefers_x (self) ->None:
    transform = extension.module_get().transform
    vector_assert(self, transform.axis_nearest(Vector((0.5, 0.5, 0))), (1, 0, 0))


#_______________________________________
# @section Transform: Direction
#_____________________________
class Direction(unittest.TestCase):
  def test_front_view (self) ->None:
    transform = extension.module_get().transform
    view = Euler((math.pi / 2, 0, 0)).to_quaternion()
    vector_assert(self, transform.direction_get(view, "RIGHT"),   ( 1, 0, 0))
    vector_assert(self, transform.direction_get(view, "LEFT"),    (-1, 0, 0))
    vector_assert(self, transform.direction_get(view, "FORWARD"), ( 0, 1, 0))
    vector_assert(self, transform.direction_get(view, "BACK"),    ( 0,-1, 0))
    vector_assert(self, transform.direction_get(view, "UP"),      ( 0, 0, 1))
    vector_assert(self, transform.direction_get(view, "DOWN"),    ( 0, 0,-1))

  def test_rotated_view_snaps (self) ->None:
    transform = extension.module_get().transform
    view = Euler((math.pi / 2, 0, math.radians(80))).to_quaternion()
    vector_assert(self, transform.direction_get(view, "RIGHT"),   ( 0, 1, 0))
    vector_assert(self, transform.direction_get(view, "FORWARD"), (-1, 0, 0))

  def test_top_view_forward_is_screen_up (self) ->None:
    transform = extension.module_get().transform
    view = Quaternion()
    vector_assert(self, transform.direction_get(view, "FORWARD"), (0, 1, 0))
    vector_assert(self, transform.direction_get(view, "RIGHT"),   (1, 0, 0))


#_______________________________________
# @section Transform: Translate
#_____________________________
class Translate(unittest.TestCase):
  def setUp (self) ->None:
    objects_clear()
    bpy.context.scene.sked.grid_step = 16
    for entry in bpy.context.scene.objects: entry.select_set(False)

  def tearDown (self) ->None:
    objects_clear()

  def test_translates_selected_by_grid_step (self) ->None:
    cube = box_create("sked_move", (0, 0, 0))
    cube.select_set(True)
    bpy.ops.sked.selection_translate(direction="UP")
    vector_assert(self, cube.location, (0, 0, 16))
    bpy.ops.sked.selection_translate(direction="RIGHT")
    vector_assert(self, cube.location, (16, 0, 16))

  def test_leaves_unselected (self) ->None:
    moved = box_create("sked_moved", (0, 0, 0))
    still = box_create("sked_still", (0, 0, 0))
    moved.select_set(True)
    bpy.ops.sked.selection_translate(direction="UP")
    vector_assert(self, moved.location, (0, 0, 16))
    vector_assert(self, still.location, (0, 0, 0))

  def test_translates_every_selected (self) ->None:
    first  = box_create("sked_first",  (0, 0, 0))
    second = box_create("sked_second", (32, 0, 0))
    first.select_set(True)
    second.select_set(True)
    bpy.ops.sked.selection_translate(direction="UP")
    vector_assert(self, first.location,  ( 0, 0, 16))
    vector_assert(self, second.location, (32, 0, 16))

  def test_translates_in_world_space_under_parent (self) ->None:
    parent = box_create("sked_parent", (0, 0, 0))
    parent.rotation_euler = (0, 0, math.pi / 2)
    child  = box_create("sked_child", (0, 0, 0))
    child.parent = parent
    bpy.context.view_layer.update()
    child.select_set(True)
    bpy.ops.sked.selection_translate(direction="RIGHT")
    bpy.context.view_layer.update()
    vector_assert(self, child.matrix_world.translation, (16, 0, 0))

  def test_child_with_selected_parent_translates_once (self) ->None:
    parent = box_create("sked_parent", (0, 0, 0))
    child  = box_create("sked_child", (8, 0, 0))
    child.parent = parent
    bpy.context.view_layer.update()
    parent.select_set(True)
    child.select_set(True)
    bpy.ops.sked.selection_translate(direction="UP")
    bpy.context.view_layer.update()
    vector_assert(self, parent.matrix_world.translation, (0, 0, 16))
    vector_assert(self, child.matrix_world.translation,  (8, 0, 16))

  def test_without_selection_cancels (self) ->None:
    self.assertEqual(bpy.ops.sked.selection_translate.poll(), False)


#_______________________________________
# @section Transform: Rotate
#_____________________________
class Rotate(unittest.TestCase):
  def setUp (self) ->None:
    objects_clear()
    preferences_get().rotate_step = 90
    for entry in bpy.context.scene.objects: entry.select_set(False)

  def tearDown (self) ->None:
    objects_clear()
    preferences_get().rotate_step = 15

  def test_step_default (self) ->None:
    preferences_get().property_unset("rotate_step")
    self.assertEqual(preferences_get().rotate_step, 15)

  def test_yaw (self) ->None:
    box = box_create("sked_box", (2000, 0, 0))
    box.select_set(True)
    bpy.ops.sked.selection_rotate(axis="YAW", reverse=False)
    bounds_assert(self, box, (1976, -8, -8), (1992, 8, 8))

  def test_yaw_reverse (self) ->None:
    box = box_create("sked_box", (2000, 0, 0))
    box.select_set(True)
    bpy.ops.sked.selection_rotate(axis="YAW", reverse=True)
    bounds_assert(self, box, (1992, -24, -8), (2008, -8, 8))

  def test_pitch (self) ->None:
    box = box_create("sked_box", (2000, 0, 0))
    box.select_set(True)
    bpy.ops.sked.selection_rotate(axis="PITCH", reverse=False)
    bounds_assert(self, box, (1992, -24, -8), (2008, -8, 8))

  def test_roll (self) ->None:
    box = box_create("sked_box", (2000, 0, 0))
    box.select_set(True)
    bpy.ops.sked.selection_rotate(axis="ROLL", reverse=False)
    bounds_assert(self, box, (1976, -8, -8), (1992, 8, 8))

  def test_full_circle_does_not_drift (self) ->None:
    box = box_create("sked_box", (2000, 0, 0))
    box.select_set(True)
    for _ in range(80): bpy.ops.sked.selection_rotate(axis="YAW", reverse=False)
    bounds_assert(self, box, (1992, -8, -8), (2008, 8, 8))
    stored = extension.module_get().transform.exact_get(box)
    expected = Matrix.Translation((2000, 0, 0))
    for row in range(4):
      for column in range(4): self.assertAlmostEqual(stored[row][column], expected[row][column], delta=1e-9)

  def test_keeps_move_made_with_blender_tools (self) ->None:
    bpy.context.scene.sked.grid_step = 16
    box = box_create("sked_box", (2000, 0, 0))
    box.select_set(True)
    bpy.ops.sked.selection_rotate(axis="YAW", reverse=False)
    box.location = (5000, 0, 0)
    bpy.context.view_layer.update()
    bpy.ops.sked.selection_translate(direction="UP")
    bpy.context.view_layer.update()
    vector_assert(self, box.matrix_world.translation, (5000, 0, 16))

  def test_corner_holds_through_every_axis (self) ->None:
    box = box_create("sked_box", (2000, 0, 0))
    box.select_set(True)
    for _ in range(7):
      for axis in ("YAW", "PITCH", "ROLL"):
        bpy.ops.sked.selection_rotate(axis=axis, reverse=False)
        bpy.context.view_layer.update()
        corners = extension.module_get().scene.corners_world(box)
        self.assertTrue(any((corner - Vector((1992, -8, -8))).length < 1e-4 for corner in corners), axis)

  def test_mirrored_parent (self) ->None:
    holder = extension.module_get().scene.empty_create(bpy.context.scene, "sked_holder", (0, 0, 0))
    holder.scale = (-1, 1, 1)
    box = box_create("sked_box", (-2000, 0, 0))
    box.parent = holder
    bpy.context.view_layer.update()
    box.select_set(True)
    bpy.ops.sked.selection_rotate(axis="YAW", reverse=False)
    bounds_assert(self, box, (1976, -8, -8), (1992, 8, 8))

  def test_group_rotates_about_what_it_holds (self) ->None:
    group = extension.module_get().scene.empty_create(bpy.context.scene, "sked_group", (-5000, 0, 0))
    box   = box_create("sked_box", (7000, 0, 0))
    box.parent = group
    bpy.context.view_layer.update()
    group.select_set(True)
    bpy.ops.sked.selection_rotate(axis="YAW", reverse=False)
    exact_bounds_assert(self, group, (1976, -8, -8), (1992, 8, 8))

  def test_child_with_selected_parent_rotates_once (self) ->None:
    parent = box_create("sked_parent", (0, 0, 0))
    child  = box_create("sked_child", (100, 0, 0))
    child.parent = parent
    bpy.context.view_layer.update()
    parent.select_set(True)
    child.select_set(True)
    bpy.ops.sked.selection_rotate(axis="YAW", reverse=False)
    vector_assert(self, extension.module_get().transform.exact_get(parent)[0:3, 3], (-16,   0, 0))
    vector_assert(self, exact_position_get(child, parent),                          (-16, 100, 0))

  def test_replaced_object_picks_its_own_corner (self) ->None:
    holder = extension.module_get().scene.empty_create(bpy.context.scene, "sked_holder", (0, 0, 0))
    holder.scale = (-1, 1, 1)
    mirrored = box_create("sked_box", (-2000, 0, 0))
    mirrored.parent = holder
    bpy.context.view_layer.update()
    mirrored.select_set(True)
    bpy.ops.sked.selection_rotate(axis="YAW", reverse=False)
    objects_clear()
    box = box_create("sked_box", (2000, 0, 0))
    box.select_set(True)
    bpy.ops.sked.selection_rotate(axis="YAW", reverse=False)
    bounds_assert(self, box, (1976, -8, -8), (1992, 8, 8))

  def test_without_selection_cancels (self) ->None:
    self.assertEqual(bpy.ops.sked.selection_rotate.poll(), False)


#_______________________________________
# @section Transform: Resize
#_____________________________
class Resize(unittest.TestCase):
  def setUp (self) ->None:
    objects_clear()
    bpy.context.scene.sked.grid_step = 16
    for entry in bpy.context.scene.objects: entry.select_set(False)

  def tearDown (self) ->None:
    objects_clear()

  def test_grow_up_keeps_bottom (self) ->None:
    box = box_create("sked_box", (2000, 0, 0))
    box.select_set(True)
    bpy.ops.sked.selection_resize(direction="UP", grow=True)
    exact_bounds_assert(self, box, (1992, -8, -8), (2008, 8, 24))

  def test_grow_right_keeps_left (self) ->None:
    box = box_create("sked_box", (2000, 0, 0))
    box.select_set(True)
    bpy.ops.sked.selection_resize(direction="RIGHT", grow=True)
    exact_bounds_assert(self, box, (1992, -8, -8), (2024, 8, 8))

  def test_shrink_stops_at_one_grid_step (self) ->None:
    box = box_create("sked_box", (2000, 0, 0))
    box.select_set(True)
    bpy.ops.sked.selection_resize(direction="UP", grow=False)
    exact_bounds_assert(self, box, (1992, -8, -8), (2008, 8, 8))

  def test_shrink_after_grow (self) ->None:
    box = box_create("sked_box", (2000, 0, 0))
    box.select_set(True)
    bpy.ops.sked.selection_resize(direction="UP", grow=True)
    bpy.ops.sked.selection_resize(direction="UP", grow=False)
    exact_bounds_assert(self, box, (1992, -8, -8), (2008, 8, 8))

  def test_snaps_to_next_grid_step (self) ->None:
    box = extension.module_get().scene.box_create(bpy.context.scene, "sked_box", (0, 0, 0), 10)
    box.select_set(True)
    bpy.ops.sked.selection_resize(direction="RIGHT", grow=True)
    exact_bounds_assert(self, box, (-10, -10, -10), (22, 10, 10))
    bpy.ops.sked.selection_resize(direction="RIGHT", grow=False)
    exact_bounds_assert(self, box, (-10, -10, -10), (6, 10, 10))

  def test_top_view_forward_is_down (self) ->None:
    box = box_create("sked_box", (2000, 0, 0))
    box.select_set(True)
    bpy.ops.sked.selection_resize(direction="FORWARD", grow=True)
    exact_bounds_assert(self, box, (1992, -8, -8), (2008, 8, 24))

  def test_rotated_resizes_its_own_axis (self) ->None:
    box = box_create("sked_box", (2000, 0, 0))
    box.rotation_euler = (0, 0, math.pi / 2)
    bpy.context.view_layer.update()
    box.select_set(True)
    bpy.ops.sked.selection_resize(direction="RIGHT", grow=True)
    exact_bounds_assert(self, box, (1976, -8, -8), (2008, 8, 8))

  def test_group_resizes_what_it_holds (self) ->None:
    group = extension.module_get().scene.empty_create(bpy.context.scene, "sked_group", (-5000, 0, 0))
    box   = box_create("sked_box", (7000, 0, 0))
    box.parent = group
    bpy.context.view_layer.update()
    group.select_set(True)
    bpy.ops.sked.selection_resize(direction="RIGHT", grow=True)
    exact_bounds_assert(self, group, (1992, -8, -8), (2024, 8, 8))

  def test_grow_and_shrink_do_not_drift (self) ->None:
    box = box_create("sked_box", (2000, 0, 0))
    box.select_set(True)
    for _ in range(40):
      bpy.ops.sked.selection_resize(direction="RIGHT", grow=True)
      bpy.ops.sked.selection_resize(direction="RIGHT", grow=False)
    stored   = extension.module_get().transform.exact_get(box)
    expected = Matrix.Translation((2000, 0, 0))
    for row in range(4):
      for column in range(4): self.assertAlmostEqual(stored[row][column], expected[row][column], delta=1e-9)

  def test_without_selection_cancels (self) ->None:
    self.assertEqual(bpy.ops.sked.selection_resize.poll(), False)


#_______________________________________
# @section Transform: Duplicate
#_____________________________
class Duplicate(unittest.TestCase):
  def setUp (self) ->None:
    objects_clear()
    bpy.context.scene.sked.grid_step = 16
    for entry in bpy.context.scene.objects: entry.select_set(False)

  def tearDown (self) ->None:
    objects_clear()

  def test_places_instance_one_step_away (self) ->None:
    box = box_create("sked_box", (2000, 0, 0))
    box.select_set(True)
    bpy.ops.sked.selection_duplicate(direction="RIGHT")
    clones = [entry for entry in bpy.context.selected_objects]
    self.assertEqual(len(clones), 1)
    self.assertNotEqual(clones[0], box)
    self.assertEqual(clones[0].data, box.data)
    exact_bounds_assert(self, clones[0], (2008, -8, -8), (2024, 8, 8))
    exact_bounds_assert(self, box,       (1992, -8, -8), (2008, 8, 8))

  def test_source_is_deselected (self) ->None:
    box = box_create("sked_box", (2000, 0, 0))
    box.select_set(True)
    bpy.ops.sked.selection_duplicate(direction="UP")
    self.assertFalse(box.select_get())

  def test_group_instance_holds_copies (self) ->None:
    group = extension.module_get().scene.empty_create(bpy.context.scene, "sked_group", (-5000, 0, 0))
    box   = box_create("sked_box", (7000, 0, 0))
    box.parent = group
    bpy.context.view_layer.update()
    group.select_set(True)
    bpy.ops.sked.selection_duplicate(direction="UP")
    clone = bpy.context.selected_objects[0]
    self.assertEqual(len(clone.children), 1)
    self.assertEqual(clone.children[0].data, box.data)
    exact_bounds_assert(self, clone, (1992, -8, 8), (2008, 8, 24))

  def test_without_selection_cancels (self) ->None:
    self.assertEqual(bpy.ops.sked.selection_duplicate.poll(), False)


#_______________________________________
# @section Transform: Mirror
#_____________________________
class MirrorAxisPick(unittest.TestCase):
  def test_side_axis (self) ->None:
    transform = extension.module_get().transform
    self.assertEqual(transform.mirror_axis_pick(2, 0, False), 0)

  def test_upright_axis (self) ->None:
    transform = extension.module_get().transform
    self.assertEqual(transform.mirror_axis_pick(2, 0, True), 1)
    self.assertEqual(transform.mirror_axis_pick(1, 0, True), 2)

  def test_same_axes (self) ->None:
    transform = extension.module_get().transform
    self.assertEqual(transform.mirror_axis_pick(0, 0, False), 0)
    self.assertEqual(transform.mirror_axis_pick(0, 0, True),  1)
#___________________
class Mirror(unittest.TestCase):
  def setUp (self) ->None:
    objects_clear()
    for entry in bpy.context.scene.objects: entry.select_set(False)

  def tearDown (self) ->None:
    objects_clear()

  def test_single_stays_in_place (self) ->None:
    box = box_create("sked_box", (2000, 0, 0))
    box.select_set(True)
    bpy.ops.sked.selection_mirror(upright=False)
    exact_bounds_assert(self, box, (1992, -8, -8), (2008, 8, 8))
    self.assertLess(numpy.linalg.det(extension.module_get().transform.exact_get(box)[0:3, 0:3]), 0)

  def test_swaps_across_selection_middle (self) ->None:
    first  = box_create("sked_first",  (2000, 0, 0))
    second = box_create("sked_second", (2100, 0, 0))
    first.select_set(True)
    second.select_set(True)
    bpy.ops.sked.selection_mirror(upright=False)
    exact_bounds_assert(self, first,  (2092, -8, -8), (2108, 8, 8))
    exact_bounds_assert(self, second, (1992, -8, -8), (2008, 8, 8))

  def test_upright_uses_third_axis (self) ->None:
    first  = box_create("sked_first",  (0, 0,   0))
    second = box_create("sked_second", (0, 100, 0))
    first.select_set(True)
    second.select_set(True)
    bpy.ops.sked.selection_mirror(upright=True)
    exact_bounds_assert(self, first,  (-8, 92, -8), (8, 108, 8))

  def test_twice_restores (self) ->None:
    box = box_create("sked_box", (2000, 0, 0))
    box.select_set(True)
    bpy.ops.sked.selection_mirror(upright=False)
    bpy.ops.sked.selection_mirror(upright=False)
    stored   = extension.module_get().transform.exact_get(box)
    expected = Matrix.Translation((2000, 0, 0))
    for row in range(4):
      for column in range(4): self.assertAlmostEqual(stored[row][column], expected[row][column], delta=1e-9)

  def test_without_selection_cancels (self) ->None:
    self.assertEqual(bpy.ops.sked.selection_mirror.poll(), False)
