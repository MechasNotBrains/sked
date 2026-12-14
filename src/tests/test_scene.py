#:_________________________________________________________________
#  sked  |  Copyright (C) Ivan Mar (sOkam!)  |  GPL-3.0-or-later  :
#:_________________________________________________________________
# @deps std
import math
import unittest
# @deps blender
import bpy
from mathutils import Vector
# @deps sked.tests
import extension


#_______________________________________
# @section Scene: Helpers
#_____________________________
def objects_clear () ->None:
  for entry in list(bpy.data.objects):
    if not entry.name.startswith("sked_"): continue
    bpy.data.objects.remove(entry)
#___________________
def vector_assert (test :unittest.TestCase, value :Vector, expected :tuple[float, float, float]) ->None:
  for axis in range(3): test.assertAlmostEqual(value[axis], expected[axis], places=4)


#_______________________________________
# @section Scene: Create
#_____________________________
class Create(unittest.TestCase):
  def tearDown (self) ->None:
    objects_clear()

  def test_box_is_closed_mesh (self) ->None:
    scene = extension.module_get().scene
    box = scene.box_create(bpy.context.scene, "sked_box", (1, 2, 3), 8)
    self.assertEqual(box.type, "MESH")
    self.assertEqual(len(box.data.vertices), 8)
    self.assertEqual(len(box.data.polygons), 6)
    vector_assert(self, box.location, (1, 2, 3))

  def test_box_is_linked_to_scene (self) ->None:
    scene = extension.module_get().scene
    box = scene.box_create(bpy.context.scene, "sked_box", (0, 0, 0), 8)
    self.assertIn(box.name, bpy.context.scene.objects)

  def test_box_faces_point_outward (self) ->None:
    scene = extension.module_get().scene
    box = scene.box_create(bpy.context.scene, "sked_box", (0, 0, 0), 8)
    for polygon in box.data.polygons:
      self.assertGreater(polygon.normal.dot(polygon.center), 0)

  def test_empty (self) ->None:
    scene = extension.module_get().scene
    empty = scene.empty_create(bpy.context.scene, "sked_empty", (4, 5, 6))
    self.assertEqual(empty.type, "EMPTY")
    self.assertIn(empty.name, bpy.context.scene.objects)
    vector_assert(self, empty.location, (4, 5, 6))


#_______________________________________
# @section Scene: Instance
#_____________________________
class Instance(unittest.TestCase):
  def tearDown (self) ->None:
    objects_clear()

  def test_shares_mesh (self) ->None:
    scene = extension.module_get().scene
    box   = scene.box_create(bpy.context.scene, "sked_box", (2000, 0, 0), 8)
    clone = scene.instance_create(box)
    self.assertNotEqual(clone, box)
    self.assertEqual(clone.data, box.data)
    self.assertIn(clone.name, bpy.context.scene.objects)
    bpy.context.view_layer.update()
    vector_assert(self, clone.matrix_world.translation, (2000, 0, 0))

  def test_group_clones_what_it_holds (self) ->None:
    scene = extension.module_get().scene
    group = scene.empty_create(bpy.context.scene, "sked_group", (-5000, 0, 0))
    box   = scene.box_create(bpy.context.scene, "sked_box", (7000, 0, 0), 8)
    box.parent = group
    clone = scene.instance_create(group)
    self.assertEqual(len(clone.children), 1)
    held = clone.children[0]
    self.assertNotEqual(held, box)
    self.assertEqual(held.data, box.data)
    self.assertEqual(len(group.children), 1)
    bpy.context.view_layer.update()
    vector_assert(self, held.matrix_world.translation, (2000, 0, 0))

  def test_keeps_parent (self) ->None:
    scene  = extension.module_get().scene
    holder = scene.empty_create(bpy.context.scene, "sked_holder", (0, 0, 0))
    box    = scene.box_create(bpy.context.scene, "sked_box", (16, 0, 0), 8)
    box.parent = holder
    clone  = scene.instance_create(box)
    self.assertEqual(clone.parent, holder)


#_______________________________________
# @section Scene: Bounds
#_____________________________
class Bounds(unittest.TestCase):
  def tearDown (self) ->None:
    objects_clear()

  def test_world_box (self) ->None:
    scene = extension.module_get().scene
    box = scene.box_create(bpy.context.scene, "sked_box", (2000, 0, 0), 8)
    lowest, highest = scene.bounds_world(box)
    vector_assert(self, lowest,  (1992, -8, -8))
    vector_assert(self, highest, (2008,  8,  8))

  def test_world_rotated_box (self) ->None:
    scene = extension.module_get().scene
    box = scene.box_create(bpy.context.scene, "sked_box", (0, 0, 0), 8)
    box.rotation_euler = (0, 0, math.pi / 4)
    lowest, highest = scene.bounds_world(box)
    reach = 8 * math.sqrt(2)
    vector_assert(self, lowest,  (-reach, -reach, -8))
    vector_assert(self, highest, ( reach,  reach,  8))

  def test_world_group_holds_children (self) ->None:
    scene = extension.module_get().scene
    group = scene.empty_create(bpy.context.scene, "sked_group", (-5000, 0, 0))
    box   = scene.box_create(bpy.context.scene, "sked_box", (7000, 0, 0), 8)
    box.parent = group
    lowest, highest = scene.bounds_world(group)
    vector_assert(self, lowest,  (1992, -8, -8))
    vector_assert(self, highest, (2008,  8,  8))

  def test_world_without_geometry (self) ->None:
    scene = extension.module_get().scene
    empty = scene.empty_create(bpy.context.scene, "sked_empty", (0, 0, 0))
    self.assertIsNone(scene.bounds_world(empty))

  def test_local_ignores_own_rotation (self) ->None:
    scene = extension.module_get().scene
    box = scene.box_create(bpy.context.scene, "sked_box", (100, 0, 0), 8)
    box.rotation_euler = (0, 0, math.pi / 4)
    lowest, highest = scene.bounds_local(box)
    vector_assert(self, lowest,  (-8, -8, -8))
    vector_assert(self, highest, ( 8,  8,  8))

  def test_local_group_holds_children (self) ->None:
    scene = extension.module_get().scene
    group = scene.empty_create(bpy.context.scene, "sked_group", (-5000, 0, 0))
    box   = scene.box_create(bpy.context.scene, "sked_box", (7000, 0, 0), 8)
    box.parent = group
    lowest, highest = scene.bounds_local(group)
    vector_assert(self, lowest,  (6992, -8, -8))
    vector_assert(self, highest, (7008,  8,  8))

  def test_local_without_geometry (self) ->None:
    scene = extension.module_get().scene
    empty = scene.empty_create(bpy.context.scene, "sked_empty", (0, 0, 0))
    self.assertIsNone(scene.bounds_local(empty))


#_______________________________________
# @section Scene: Corners
#_____________________________
class Corners(unittest.TestCase):
  def tearDown (self) ->None:
    objects_clear()

  def test_order (self) ->None:
    scene = extension.module_get().scene
    box = scene.box_create(bpy.context.scene, "sked_box", (2000, 0, 0), 8)
    corners = scene.corners_world(box)
    self.assertEqual(len(corners), 8)
    vector_assert(self, corners[0], (1992, -8, -8))
    vector_assert(self, corners[1], (1992, -8,  8))
    vector_assert(self, corners[2], (1992,  8, -8))
    vector_assert(self, corners[7], (2008,  8,  8))

  def test_follow_rotation (self) ->None:
    scene = extension.module_get().scene
    box = scene.box_create(bpy.context.scene, "sked_box", (0, 0, 0), 8)
    box.rotation_euler = (0, 0, math.pi / 2)
    corners = scene.corners_world(box)
    vector_assert(self, corners[0], (8, -8, -8))

  def test_without_geometry (self) ->None:
    scene = extension.module_get().scene
    empty = scene.empty_create(bpy.context.scene, "sked_empty", (0, 0, 0))
    self.assertEqual(scene.corners_world(empty), [])

  def test_local_ignore_placement (self) ->None:
    scene = extension.module_get().scene
    box = scene.box_create(bpy.context.scene, "sked_box", (2000, 0, 0), 8)
    box.rotation_euler = (0, 0, math.pi / 3)
    corners = scene.corners_local(box)
    self.assertEqual(len(corners), 8)
    vector_assert(self, corners[0], (-8, -8, -8))
    vector_assert(self, corners[7], ( 8,  8,  8))

  def test_local_group_holds_children (self) ->None:
    scene = extension.module_get().scene
    group = scene.empty_create(bpy.context.scene, "sked_group", (-5000, 0, 0))
    group.rotation_euler = (0, 0, math.pi / 2)
    box   = scene.box_create(bpy.context.scene, "sked_box", (7000, 0, 0), 8)
    box.parent = group
    corners = scene.corners_local(group)
    self.assertEqual(corners[0][0], 6992)
    self.assertEqual(corners[7][0], 7008)
