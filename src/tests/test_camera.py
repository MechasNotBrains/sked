#:_________________________________________________________________
#  sked  |  Copyright (C) Ivan Mar (sOkam!)  |  GPL-3.0-or-later  :
#:_________________________________________________________________
# @deps std
import math
import types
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
class MoveAction(unittest.TestCase):
  def test_release_finishes (self) ->None:
    camera = extension.module_get().camera
    self.assertEqual(camera.move_action("W", "W", "RELEASE"), "FINISH")

  def test_window_deactivate_finishes (self) ->None:
    camera = extension.module_get().camera
    self.assertEqual(camera.move_action("W", "WINDOW_DEACTIVATE", "NOTHING"), "FINISH")

  def test_key_drag_is_consumed (self) ->None:
    camera = extension.module_get().camera
    self.assertEqual(camera.move_action("W", "W", "CLICK_DRAG"), "CONSUME")

  def test_key_click_is_consumed (self) ->None:
    camera = extension.module_get().camera
    self.assertEqual(camera.move_action("W", "W", "CLICK"), "CONSUME")

  def test_key_press_is_consumed (self) ->None:
    camera = extension.module_get().camera
    self.assertEqual(camera.move_action("W", "W", "PRESS"), "CONSUME")

  def test_timer_moves (self) ->None:
    camera = extension.module_get().camera
    self.assertEqual(camera.move_action("W", "TIMER", "NOTHING"), "MOVE")

  def test_other_key_passes (self) ->None:
    camera = extension.module_get().camera
    self.assertEqual(camera.move_action("W", "A", "RELEASE"), "PASS")

  def test_mouse_move_passes (self) ->None:
    camera = extension.module_get().camera
    self.assertEqual(camera.move_action("W", "MOUSEMOVE", "NOTHING"), "PASS")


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
class WindowRecord:
  def __init__ (self) ->None:
    self.warps = []
  def cursor_warp (self, x :int, y :int) ->None:
    self.warps.append((x, y))
  def cursor_modal_set (self, _cursor :str) ->None:
    pass
  def cursor_modal_restore (self) ->None:
    pass
#___________________
def look_context () ->types.SimpleNamespace:
  region = types.SimpleNamespace(view_location=Vector((0, 0, 0)), view_rotation=Quaternion(), view_distance=10.0, view_perspective="PERSP")
  return types.SimpleNamespace(
    region_data    = region,
    window         = WindowRecord(),
    window_manager = types.SimpleNamespace(modal_handler_add=lambda _operator: None),
    area           = types.SimpleNamespace(tag_redraw=lambda: None),
    preferences    = bpy.context.preferences)
#___________________
def mouse_event (kind :str, value :str, x :int, y :int) ->types.SimpleNamespace:
  return types.SimpleNamespace(type=kind, value=value, mouse_x=x, mouse_y=y)
#___________________
def look_start (context :types.SimpleNamespace, x :int, y :int) ->types.SimpleNamespace:
  result = types.SimpleNamespace()
  extension.module_get().camera.CameraLook.invoke(result, context, mouse_event("RIGHTMOUSE", "PRESS", x, y))
  return result
#___________________
def look_move (operator :types.SimpleNamespace, context :types.SimpleNamespace, x :int, y :int) ->None:
  extension.module_get().camera.CameraLook.modal(operator, context, mouse_event("MOUSEMOVE", "NOTHING", x, y))
#___________________
class Capture(unittest.TestCase):
  def test_delta_from_last (self) ->None:
    camera = extension.module_get().camera
    self.assertEqual(camera.delta_get((510, 340), (500, 350)), (10, -10))

  def test_no_delta_without_movement (self) ->None:
    camera = extension.module_get().camera
    self.assertEqual(camera.delta_get((500, 350), (500, 350)), (0, 0))

  def test_grabs_cursor (self) ->None:
    camera = extension.module_get().camera
    self.assertIn("GRAB_CURSOR", camera.CameraLook.bl_options)

  def test_start_does_not_warp (self) ->None:
    context = look_context()
    look_start(context, 100, 100)
    self.assertEqual(context.window.warps, [])

  def test_move_at_click_does_not_turn (self) ->None:
    context  = look_context()
    operator = look_start(context, 100, 100)
    look_move(operator, context, 100, 100)
    self.assertEqual(context.region_data.view_rotation, Quaternion())

  def test_turns_by_movement_since_last_event (self) ->None:
    camera      = extension.module_get().camera
    context     = look_context()
    operator    = look_start(context, 100, 100)
    sensitivity = camera.look_angle(preferences_get().look_sensitivity)
    look_move(operator, context, 110, 100)
    look_move(operator, context, 120, 100)
    expected = camera.look_get(camera.look_get(Quaternion(), 10, 0, sensitivity), 10, 0, sensitivity)
    for axis in range(4): self.assertAlmostEqual(context.region_data.view_rotation[axis], expected[axis], places=6)

  def test_move_does_not_warp (self) ->None:
    context  = look_context()
    operator = look_start(context, 100, 100)
    look_move(operator, context, 130, 90)
    self.assertEqual(context.window.warps, [])

  def test_release_returns_to_click (self) ->None:
    camera   = extension.module_get().camera
    context  = look_context()
    operator = look_start(context, 100, 100)
    look_move(operator, context, 130, 90)
    camera.CameraLook.modal(operator, context, mouse_event("RIGHTMOUSE", "RELEASE", 130, 90))
    self.assertEqual(context.window.warps, [(100, 100)])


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
    self.assertEqual(preferences.look_sensitivity, 5)
    self.assertEqual(preferences.scroll_speed, 0.5)
    self.assertEqual(preferences.move_speed_factor, 2)

  def test_look_angle_default (self) ->None:
    camera = extension.module_get().camera
    self.assertAlmostEqual(camera.look_angle(5), 0.005)


#_______________________________________
# @section Camera: Operators
#_____________________________
class Operators(unittest.TestCase):
  def test_registered (self) ->None:
    for name in ("SKED_OT_camera_move", "SKED_OT_camera_look", "SKED_OT_camera_scroll", "SKED_OT_camera_speed"):
      self.assertTrue(hasattr(bpy.types, name), name)
