#:_________________________________________________________________
#  sked  |  Copyright (C) Ivan Mar (sOkam!)  |  GPL-3.0-or-later  :
#:_________________________________________________________________
# @deps std
import unittest
# @deps blender
import bpy
from mathutils import Vector
# @deps sked.tests
import extension


#_______________________________________
# @section Group: Helpers
#_____________________________
def objects_clear () ->None:
  for entry in list(bpy.data.objects):
    if not entry.name.startswith("sked_"): continue
    bpy.data.objects.remove(entry)
#___________________
def selection_clear () ->None:
  for entry in bpy.context.scene.objects: entry.select_set(False)
#___________________
def box_create (name :str, location :tuple[float, float, float]) ->bpy.types.Object:
  return extension.module_get().scene.box_create(bpy.context.scene, name, location, 8)
#___________________
def empty_create (name :str, location :tuple[float, float, float]) ->bpy.types.Object:
  return extension.module_get().scene.empty_create(bpy.context.scene, name, location)
#___________________
def vector_assert (test :unittest.TestCase, value :Vector, expected :tuple[float, float, float]) ->None:
  for axis in range(3): test.assertAlmostEqual(value[axis], expected[axis], places=5)


#_______________________________________
# @section Group: Create
#_____________________________
class Create(unittest.TestCase):
  def setUp (self) ->None:
    objects_clear()
    selection_clear()

  def tearDown (self) ->None:
    objects_clear()

  def test_holds_selection (self) ->None:
    first  = box_create("sked_first",  (0, 0, 0))
    second = box_create("sked_second", (32, 0, 0))
    first.select_set(True)
    second.select_set(True)
    bpy.ops.sked.selection_group()
    group = first.parent
    self.assertIsNotNone(group)
    self.assertEqual(group.type, "EMPTY")
    self.assertEqual(second.parent, group)

  def test_keeps_world_placement (self) ->None:
    first  = box_create("sked_first",  (100, 0, 0))
    first.select_set(True)
    bpy.ops.sked.selection_group()
    bpy.context.view_layer.update()
    vector_assert(self, first.matrix_world.translation, (100, 0, 0))

  def test_selects_group (self) ->None:
    first = box_create("sked_first", (0, 0, 0))
    first.select_set(True)
    bpy.ops.sked.selection_group()
    self.assertEqual(bpy.context.selected_objects, [first.parent])

  def test_stays_under_owner (self) ->None:
    holder = empty_create("sked_holder", (0, 0, 0))
    first  = box_create("sked_first", (0, 0, 0))
    first.parent = holder
    first.select_set(True)
    bpy.ops.sked.selection_group()
    self.assertEqual(first.parent.parent, holder)


#_______________________________________
# @section Group: Ungroup
#_____________________________
class Ungroup(unittest.TestCase):
  def setUp (self) ->None:
    objects_clear()
    selection_clear()

  def tearDown (self) ->None:
    objects_clear()

  def test_releases_children_in_place (self) ->None:
    group = empty_create("sked_group", (100, 0, 0))
    box   = box_create("sked_box", (10, 0, 0))
    box.parent = group
    bpy.context.view_layer.update()
    group.select_set(True)
    bpy.ops.sked.selection_ungroup()
    bpy.context.view_layer.update()
    self.assertIsNone(box.parent)
    vector_assert(self, box.matrix_world.translation, (110, 0, 0))

  def test_removes_group (self) ->None:
    group = empty_create("sked_group", (0, 0, 0))
    box   = box_create("sked_box", (0, 0, 0))
    box.parent = group
    group.select_set(True)
    bpy.ops.sked.selection_ungroup()
    self.assertNotIn("sked_group", bpy.data.objects)
    self.assertEqual(bpy.context.selected_objects, [])

  def test_children_go_to_owner (self) ->None:
    holder = empty_create("sked_holder", (0, 0, 0))
    group  = empty_create("sked_group", (0, 0, 0))
    box    = box_create("sked_box", (0, 0, 0))
    group.parent = holder
    box.parent   = group
    group.select_set(True)
    bpy.ops.sked.selection_ungroup()
    self.assertEqual(box.parent, holder)

  def test_ignores_brushes (self) ->None:
    box = box_create("sked_box", (0, 0, 0))
    box.select_set(True)
    bpy.ops.sked.selection_ungroup()
    self.assertIn("sked_box", bpy.data.objects)


#_______________________________________
# @section Group: Unlink
#_____________________________
class Unlink(unittest.TestCase):
  def setUp (self) ->None:
    objects_clear()
    selection_clear()

  def tearDown (self) ->None:
    objects_clear()

  def test_brush_gets_own_mesh (self) ->None:
    box   = box_create("sked_box", (0, 0, 0))
    clone = extension.module_get().scene.instance_create(box)
    clone.select_set(True)
    bpy.ops.sked.selection_unlink()
    self.assertNotEqual(clone.data, box.data)
    self.assertEqual(len(clone.data.vertices), len(box.data.vertices))

  def test_group_contents_get_own_meshes (self) ->None:
    group = empty_create("sked_group", (0, 0, 0))
    box   = box_create("sked_box", (0, 0, 0))
    box.parent = group
    clone = extension.module_get().scene.instance_create(group)
    clone.select_set(True)
    bpy.ops.sked.selection_unlink()
    self.assertNotEqual(clone.children[0].data, box.data)
    self.assertEqual(box.parent, group)
