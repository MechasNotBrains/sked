#:_________________________________________________________________
#  sked  |  Copyright (C) Ivan Mar (sOkam!)  |  GPL-3.0-or-later  :
#:_________________________________________________________________
# @deps std
import math
import unittest
# @deps blender
import bpy
from mathutils import Euler, Quaternion, Vector
# @deps sked.tests
import extension


#_______________________________________
# @section Camera: Helpers
#_____________________________
front = Euler((math.pi / 2, 0, 0)).to_quaternion()
#___________________
def vector_assert (test :unittest.TestCase, value :Vector, expected :tuple[float, float, float]) ->None:
  for axis in range(3): test.assertAlmostEqual(value[axis], expected[axis], places=5)
#___________________
def preferences_get () ->bpy.types.AddonPreferences:
  return bpy.context.preferences.addons[extension.name].preferences


#_______________________________________
# @section Camera: Eye
#_____________________________
class Eye(unittest.TestCase):
  def test_top_view (self) ->None:
    camera = extension.module_get().camera
    vector_assert(self, camera.eye_get(Vector((1, 2, 3)), Quaternion(), 10), (1, 2, 13))

  def test_front_view (self) ->None:
    camera = extension.module_get().camera
    vector_assert(self, camera.eye_get(Vector((0, 0, 0)), front, 10), (0, -10, 0))

  def test_location_keeps_eye (self) ->None:
    camera = extension.module_get().camera
    eye = Vector((5, 6, 7))
    vector_assert(self, camera.eye_get(camera.location_get(eye, front, 10), front, 10), (5, 6, 7))


#_______________________________________
# @section Camera: Move
#_____________________________
class Move(unittest.TestCase):
  def test_front_view (self) ->None:
    camera = extension.module_get().camera
    vector_assert(self, camera.offset_get(front, "FORWARD", 4), ( 0,  4,  0))
    vector_assert(self, camera.offset_get(front, "BACK",    4), ( 0, -4,  0))
    vector_assert(self, camera.offset_get(front, "RIGHT",   4), ( 4,  0,  0))
    vector_assert(self, camera.offset_get(front, "LEFT",    4), (-4,  0,  0))
    vector_assert(self, camera.offset_get(front, "UP",      4), ( 0,  0,  4))
    vector_assert(self, camera.offset_get(front, "DOWN",    4), ( 0,  0, -4))

  def test_top_view_forward_is_down (self) ->None:
    camera = extension.module_get().camera
    vector_assert(self, camera.offset_get(Quaternion(), "FORWARD", 4), (0, 0, -4))


#_______________________________________
# @section Camera: Look
#_____________________________
class Look(unittest.TestCase):
  def test_mouse_right_looks_right (self) ->None:
    camera  = extension.module_get().camera
    turned  = camera.look_get(front, 10, 0, 0.01)
    forward = turned @ Vector((0, 0, -1))
    self.assertGreater(forward.x, 0)
    self.assertAlmostEqual(forward.z, 0, places=5)

  def test_mouse_up_looks_up (self) ->None:
    camera  = extension.module_get().camera
    turned  = camera.look_get(front, 0, 10, 0.01)
    forward = turned @ Vector((0, 0, -1))
    self.assertGreater(forward.z, 0)

  def test_never_rolls (self) ->None:
    camera = extension.module_get().camera
    turned = front
    for _ in range(20): turned = camera.look_get(turned, 7, -5, 0.01)
    right = turned @ Vector((1, 0, 0))
    self.assertAlmostEqual(right.z, 0, places=5)
#___________________
class LookAction(unittest.TestCase):
  def test_release_finishes (self) ->None:
    camera = extension.module_get().camera
    self.assertEqual(camera.look_action("RIGHTMOUSE", "RIGHTMOUSE", "RELEASE"), "FINISH")

  def test_key_drag_is_consumed (self) ->None:
    camera = extension.module_get().camera
    self.assertEqual(camera.look_action("RIGHTMOUSE", "RIGHTMOUSE", "CLICK_DRAG"), "CONSUME")

  def test_key_click_is_consumed (self) ->None:
    camera = extension.module_get().camera
    self.assertEqual(camera.look_action("RIGHTMOUSE", "RIGHTMOUSE", "CLICK"), "CONSUME")

  def test_key_double_click_is_consumed (self) ->None:
    camera = extension.module_get().camera
    self.assertEqual(camera.look_action("RIGHTMOUSE", "RIGHTMOUSE", "DOUBLE_CLICK"), "CONSUME")

  def test_key_press_is_consumed (self) ->None:
    camera = extension.module_get().camera
    self.assertEqual(camera.look_action("RIGHTMOUSE", "RIGHTMOUSE", "PRESS"), "CONSUME")

  def test_mouse_move_looks (self) ->None:
    camera = extension.module_get().camera
    self.assertEqual(camera.look_action("RIGHTMOUSE", "MOUSEMOVE", "NOTHING"), "LOOK")

  def test_other_key_passes (self) ->None:
    camera = extension.module_get().camera
    self.assertEqual(camera.look_action("RIGHTMOUSE", "W", "PRESS"), "PASS")

  def test_timer_passes (self) ->None:
    camera = extension.module_get().camera
    self.assertEqual(camera.look_action("RIGHTMOUSE", "TIMER", "NOTHING"), "PASS")


#_______________________________________
# @section Camera: Capture
#_____________________________
class Region:
  def __init__ (self, x :int, y :int, width :int, height :int) ->None:
    self.x      = x
    self.y      = y
    self.width  = width
    self.height = height
#___________________
class Capture(unittest.TestCase):
  def test_center_in_window (self) ->None:
    camera = extension.module_get().camera
    self.assertEqual(camera.center_get(Region(100, 50, 800, 600)), (500, 350))

  def test_center_rounds_down (self) ->None:
    camera = extension.module_get().camera
    self.assertEqual(camera.center_get(Region(0, 0, 801, 601)), (400, 300))

  def test_delta_from_center (self) ->None:
    camera = extension.module_get().camera
    self.assertEqual(camera.delta_get((510, 340), (500, 350)), (10, -10))

  def test_no_delta_at_center (self) ->None:
    camera = extension.module_get().camera
    self.assertEqual(camera.delta_get((500, 350), (500, 350)), (0, 0))


#_______________________________________
# @section Camera: Speed
#_____________________________
class Speed(unittest.TestCase):
  def test_faster (self) ->None:
    camera = extension.module_get().camera
    self.assertEqual(camera.speed_next(256, True, 2), 512)

  def test_slower (self) ->None:
    camera = extension.module_get().camera
    self.assertEqual(camera.speed_next(256, False, 2), 128)


#_______________________________________
# @section Camera: Preferences
#_____________________________
class Preferences(unittest.TestCase):
  def test_defaults (self) ->None:
    preferences = preferences_get()
    for name in ("move_speed", "look_sensitivity", "scroll_speed", "move_speed_factor"): preferences.property_unset(name)
    self.assertEqual(preferences.move_speed, 256)
    self.assertAlmostEqual(preferences.look_sensitivity, 0.005)
    self.assertEqual(preferences.scroll_speed, 0.5)
    self.assertEqual(preferences.move_speed_factor, 2)


#_______________________________________
# @section Camera: Operators
#_____________________________
class Operators(unittest.TestCase):
  def test_registered (self) ->None:
    for name in ("SKED_OT_camera_move", "SKED_OT_camera_look", "SKED_OT_camera_scroll", "SKED_OT_camera_speed"):
      self.assertTrue(hasattr(bpy.types, name), name)
