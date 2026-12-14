#:_________________________________________________________________
#  sked  |  Copyright (C) Ivan Mar (sOkam!)  |  GPL-3.0-or-later  :
#:_________________________________________________________________
# @deps std
import math
import unittest
# @deps blender
import bpy
import bmesh
from mathutils import Vector
# @deps sked.tests
import extension


#_______________________________________
# @section Edit: Helpers
#_____________________________
top = {1, 3, 5, 7}
#___________________
def objects_clear () ->None:
  if bpy.context.mode != "OBJECT": bpy.ops.object.mode_set(mode="OBJECT")
  for entry in list(bpy.data.objects):
    if not entry.name.startswith("sked_"): continue
    bpy.data.objects.remove(entry)
#___________________
def box_create (name :str, location :tuple[float, float, float]) ->bpy.types.Object:
  return extension.module_get().scene.box_create(bpy.context.scene, name, location, 8)
#___________________
def edit_enter (entry :bpy.types.Object, selected :set[int]) ->None:
  for other in bpy.context.scene.objects: other.select_set(False)
  entry.select_set(True)
  bpy.context.view_layer.objects.active = entry
  bpy.ops.object.mode_set(mode="EDIT")
  edited = bmesh.from_edit_mesh(entry.data)
  for vertex in edited.verts: vertex.select_set(vertex.index in selected)
  edited.select_flush_mode()
  bmesh.update_edit_mesh(entry.data)
#___________________
def edit_exit () ->None:
  bpy.ops.object.mode_set(mode="OBJECT")
#___________________
def vertices_world (entry :bpy.types.Object) ->list[Vector]:
  bpy.context.view_layer.update()
  return [entry.matrix_world @ vertex.co for vertex in entry.data.vertices]
#___________________
def vector_assert (test :unittest.TestCase, value :Vector, expected :tuple[float, float, float]) ->None:
  for axis in range(3): test.assertAlmostEqual(value[axis], expected[axis], places=4)


#_______________________________________
# @section Edit: Translate
#_____________________________
class Translate(unittest.TestCase):
  def setUp (self) ->None:
    objects_clear()
    bpy.context.scene.sked.grid_step = 16

  def tearDown (self) ->None:
    objects_clear()

  def test_moves_selected_vertices (self) ->None:
    box = box_create("sked_box", (2000, 0, 0))
    edit_enter(box, top)
    bpy.ops.sked.selection_translate(direction="UP")
    edit_exit()
    placed = vertices_world(box)
    for index in range(8):
      self.assertAlmostEqual(placed[index].z, 24 if index in top else -8, places=4)

  def test_keeps_object_in_place (self) ->None:
    box = box_create("sked_box", (2000, 0, 0))
    edit_enter(box, top)
    bpy.ops.sked.selection_translate(direction="UP")
    edit_exit()
    vector_assert(self, box.location, (2000, 0, 0))

  def test_moves_in_world_space (self) ->None:
    box = box_create("sked_box", (2000, 0, 0))
    box.rotation_euler = (0, 0, math.pi / 2)
    bpy.context.view_layer.update()
    edit_enter(box, top)
    before = vertices_world(box)
    bpy.ops.sked.selection_translate(direction="RIGHT")
    edit_exit()
    after = vertices_world(box)
    for index in top: vector_assert(self, after[index] - before[index], (16, 0, 0))


#_______________________________________
# @section Edit: Rotate
#_____________________________
class Rotate(unittest.TestCase):
  def setUp (self) ->None:
    objects_clear()
    bpy.context.preferences.addons[extension.name].preferences.rotate_step = 90

  def tearDown (self) ->None:
    objects_clear()
    bpy.context.preferences.addons[extension.name].preferences.rotate_step = 15

  def test_rotates_selected_about_their_corner (self) ->None:
    box = box_create("sked_box", (2000, 0, 0))
    edit_enter(box, top)
    bpy.ops.sked.selection_rotate(axis="YAW", reverse=False)
    edit_exit()
    placed = vertices_world(box)
    self.assertAlmostEqual(min(placed[index].x for index in top), 1976, places=4)
    self.assertAlmostEqual(max(placed[index].x for index in top), 1992, places=4)
    self.assertAlmostEqual(min(placed[index].y for index in top), -8, places=4)
    self.assertAlmostEqual(max(placed[index].y for index in top),  8, places=4)

  def test_leaves_unselected (self) ->None:
    box = box_create("sked_box", (2000, 0, 0))
    edit_enter(box, top)
    bpy.ops.sked.selection_rotate(axis="YAW", reverse=False)
    edit_exit()
    placed = vertices_world(box)
    for index in set(range(8)) - top:
      self.assertIn(round(placed[index].x), (1992, 2008))
      self.assertEqual(round(placed[index].z), -8)

  def test_keeps_object_in_place (self) ->None:
    box = box_create("sked_box", (2000, 0, 0))
    edit_enter(box, top)
    bpy.ops.sked.selection_rotate(axis="YAW", reverse=False)
    edit_exit()
    vector_assert(self, box.location, (2000, 0, 0))
    vector_assert(self, box.rotation_euler, (0, 0, 0))

  def test_full_circle_returns (self) ->None:
    box = box_create("sked_box", (2000, 0, 0))
    before = vertices_world(box)
    edit_enter(box, top)
    for _ in range(4): bpy.ops.sked.selection_rotate(axis="YAW", reverse=False)
    edit_exit()
    after = vertices_world(box)
    for index in range(8): vector_assert(self, after[index], tuple(before[index]))


#_______________________________________
# @section Edit: Resize
#_____________________________
class Resize(unittest.TestCase):
  def setUp (self) ->None:
    objects_clear()
    bpy.context.scene.sked.grid_step = 16

  def tearDown (self) ->None:
    objects_clear()

  def test_grows_selected_from_low_side (self) ->None:
    box = box_create("sked_box", (2000, 0, 0))
    edit_enter(box, top)
    bpy.ops.sked.selection_resize(direction="RIGHT", grow=True)
    edit_exit()
    placed = vertices_world(box)
    self.assertAlmostEqual(min(placed[index].x for index in top), 1992, places=4)
    self.assertAlmostEqual(max(placed[index].x for index in top), 2024, places=4)

  def test_leaves_unselected (self) ->None:
    box = box_create("sked_box", (2000, 0, 0))
    edit_enter(box, top)
    bpy.ops.sked.selection_resize(direction="RIGHT", grow=True)
    edit_exit()
    placed = vertices_world(box)
    bottom = set(range(8)) - top
    self.assertAlmostEqual(max(placed[index].x for index in bottom), 2008, places=4)

  def test_shrink_stops_at_one_grid_step (self) ->None:
    box = box_create("sked_box", (2000, 0, 0))
    edit_enter(box, top)
    bpy.ops.sked.selection_resize(direction="RIGHT", grow=False)
    edit_exit()
    placed = vertices_world(box)
    self.assertAlmostEqual(max(placed[index].x for index in top), 2008, places=4)

  def test_flat_axis_does_nothing (self) ->None:
    box = box_create("sked_box", (2000, 0, 0))
    edit_enter(box, top)
    bpy.ops.sked.selection_resize(direction="UP", grow=True)
    edit_exit()
    placed = vertices_world(box)
    for index in top: self.assertAlmostEqual(placed[index].z, 8, places=4)

  def test_keeps_object_in_place (self) ->None:
    box = box_create("sked_box", (2000, 0, 0))
    edit_enter(box, top)
    bpy.ops.sked.selection_resize(direction="RIGHT", grow=True)
    edit_exit()
    vector_assert(self, box.scale, (1, 1, 1))


#_______________________________________
# @section Edit: Duplicate
#_____________________________
class Duplicate(unittest.TestCase):
  def setUp (self) ->None:
    objects_clear()
    bpy.context.scene.sked.grid_step = 16

  def tearDown (self) ->None:
    objects_clear()

  def test_copies_selection_one_step_away (self) ->None:
    box = box_create("sked_box", (2000, 0, 0))
    edit_enter(box, set(range(8)))
    bpy.ops.sked.selection_duplicate(direction="UP")
    edit_exit()
    self.assertEqual(len(box.data.vertices), 16)
    self.assertEqual(len(box.data.polygons), 12)
    placed = vertices_world(box)
    self.assertAlmostEqual(max(vertex.z for vertex in placed), 24, places=4)

  def test_selects_copy (self) ->None:
    box = box_create("sked_box", (2000, 0, 0))
    edit_enter(box, set(range(8)))
    bpy.ops.sked.selection_duplicate(direction="UP")
    edit_exit()
    placed  = vertices_world(box)
    chosen  = [placed[vertex.index] for vertex in box.data.vertices if vertex.select]
    self.assertEqual(len(chosen), 8)
    self.assertAlmostEqual(min(vertex.z for vertex in chosen), 8, places=4)


#_______________________________________
# @section Edit: Mirror
#_____________________________
class Mirror(unittest.TestCase):
  def setUp (self) ->None:
    objects_clear()
    bpy.context.scene.sked.grid_step = 64

  def tearDown (self) ->None:
    objects_clear()

  def test_swaps_across_selection_middle (self) ->None:
    box = box_create("sked_box", (2000, 0, 0))
    edit_enter(box, top)
    bpy.ops.sked.selection_translate(direction="RIGHT")
    edit_exit()
    edit_enter(box, set(range(8)))
    bpy.ops.sked.selection_mirror(upright=False)
    edit_exit()
    placed = vertices_world(box)
    bottom = set(range(8)) - top
    self.assertAlmostEqual(min(placed[index].x for index in top),    1992, places=4)
    self.assertAlmostEqual(min(placed[index].x for index in bottom), 2056, places=4)

  def test_faces_stay_outward (self) ->None:
    box = box_create("sked_box", (2000, 0, 0))
    edit_enter(box, set(range(8)))
    bpy.ops.sked.selection_mirror(upright=False)
    edit_exit()
    box.data.update()
    for polygon in box.data.polygons:
      self.assertGreater(polygon.normal.dot(polygon.center), 0)

  def test_keeps_object_in_place (self) ->None:
    box = box_create("sked_box", (2000, 0, 0))
    edit_enter(box, set(range(8)))
    bpy.ops.sked.selection_mirror(upright=False)
    edit_exit()
    vector_assert(self, box.scale, (1, 1, 1))
