#:_________________________________________________________________
#  sked  |  Copyright (C) Ivan Mar (sOkam!)  |  GPL-3.0-or-later  :
#:_________________________________________________________________
# @deps std
import time
# @deps blender
import bpy
from mathutils import Quaternion, Vector
# @deps sked
from . import cfg
from . import ids


#_______________________________________
# @section Camera: Configuration
#_____________________________
directions = (
  ("FORWARD", "Forward", "Move forward, relative to the camera view direction"),
  ("BACK",    "Back",    "Move back, relative to the camera view direction"),
  ("LEFT",    "Left",    "Move left, relative to the camera view direction"),
  ("RIGHT",   "Right",   "Move right, relative to the camera view direction"),
  ("UP",      "Up",      "Move up, relative to the camera view direction"),
  ("DOWN",    "Down",    "Move down, relative to the camera view direction"),
)
offsets = {
  "FORWARD" : Vector(( 0,  0, -1)),
  "BACK"    : Vector(( 0,  0,  1)),
  "LEFT"    : Vector((-1,  0,  0)),
  "RIGHT"   : Vector(( 1,  0,  0)),
  "UP"      : Vector(( 0,  1,  0)),
  "DOWN"    : Vector(( 0, -1,  0)),
}
update_interval = 1.0 / 120.0


#_______________________________________
# @section Camera: View
#_____________________________
def eye_get (location :Vector, rotation :Quaternion, distance :float) ->Vector:
  return location + rotation @ Vector((0, 0, distance))
#___________________
def location_get (eye :Vector, rotation :Quaternion, distance :float) ->Vector:
  return eye - rotation @ Vector((0, 0, distance))
#___________________
def offset_get (rotation :Quaternion, direction :str, distance :float) ->Vector:
  return rotation @ offsets[direction] * distance
#___________________
def look_get (rotation :Quaternion, right :float, up :float, sensitivity :float) ->Quaternion:
  return Quaternion((0, 0, 1), -right * sensitivity) @ rotation @ Quaternion((1, 0, 0), up * sensitivity)
#___________________
def look_angle (sensitivity :float) ->float:
  return sensitivity / 1000
#___________________
def speed_next (speed :float, faster :bool, factor :float) ->float:
  return speed * factor if faster else speed / factor
#___________________
def preferences_get (context :bpy.types.Context) ->bpy.types.AddonPreferences:
  return context.preferences.addons[cfg.module].preferences
#___________________
def view_poll (context :bpy.types.Context) ->bool:
  return isinstance(context.region_data, bpy.types.RegionView3D)
#___________________
def view_move (region :bpy.types.RegionView3D, offset :Vector) ->None:
  region.view_perspective = "PERSP"
  region.view_location    = region.view_location + offset
#___________________
def view_look (region :bpy.types.RegionView3D, rotation :Quaternion) ->None:
  eye = eye_get(region.view_location, region.view_rotation, region.view_distance)
  region.view_perspective = "PERSP"
  region.view_rotation    = rotation
  region.view_location    = location_get(eye, rotation, region.view_distance)
#___________________
def delta_get (mouse :tuple[int, int], last :tuple[int, int]) ->tuple[int, int]:
  return (mouse[0] - last[0], mouse[1] - last[1])
#___________________
def move_action (key :str, event_type :str, event_value :str) ->str:
  if event_type == key and event_value == "RELEASE": return "FINISH"
  if event_type == "WINDOW_DEACTIVATE": return "FINISH"
  if event_type == key: return "CONSUME"
  if event_type in ("LEFTMOUSE", "MIDDLEMOUSE"): return "CONSUME"
  if event_type == "TIMER": return "MOVE"
  return "PASS"
#___________________
def look_action (key :str, event_type :str, event_value :str) ->str:
  if event_type == key and event_value == "RELEASE": return "FINISH"
  if event_type == key: return "CONSUME"
  if event_type == "MOUSEMOVE": return "LOOK"
  return "PASS"


#_______________________________________
# @section Camera: Move
#_____________________________
class CameraMove (bpy.types.Operator):
  bl_idname  = ids.camera_move
  bl_label   = "Move Camera"
  direction  : bpy.props.EnumProperty(name="Direction", items=directions, default="FORWARD")
  #___________________
  @classmethod
  def poll (cls, context :bpy.types.Context) ->bool:
    return view_poll(context)
  #___________________
  def invoke (self, context :bpy.types.Context, event :bpy.types.Event) ->set[str]:
    self.key   = event.type
    self.last  = time.perf_counter()
    self.timer = context.window_manager.event_timer_add(update_interval, window=context.window)
    context.window_manager.modal_handler_add(self)
    return {"RUNNING_MODAL"}
  #___________________
  def modal (self, context :bpy.types.Context, event :bpy.types.Event) ->set[str]:
    action = move_action(self.key, event.type, event.value)
    if action == "FINISH":
      context.window_manager.event_timer_remove(self.timer)
      return {"FINISHED"}
    if action == "CONSUME": return {"RUNNING_MODAL"}
    if action == "PASS": return {"PASS_THROUGH"}
    now       = time.perf_counter()
    elapsed   = now - self.last
    self.last = now
    region    = context.region_data
    view_move(region, offset_get(region.view_rotation, self.direction, preferences_get(context).move_speed * elapsed))
    context.area.tag_redraw()
    return {"PASS_THROUGH"}


#_______________________________________
# @section Camera: Look
#_____________________________
class CameraLook (bpy.types.Operator):
  bl_idname  = ids.camera_look
  bl_label   = "Look Camera"
  bl_options = {"GRAB_CURSOR"}
  #___________________
  @classmethod
  def poll (cls, context :bpy.types.Context) ->bool:
    return view_poll(context)
  #___________________
  def invoke (self, context :bpy.types.Context, event :bpy.types.Event) ->set[str]:
    self.key   = event.type
    self.start = (event.mouse_x, event.mouse_y)
    self.last  = self.start
    context.window.cursor_modal_set("NONE")
    context.window_manager.modal_handler_add(self)
    return {"RUNNING_MODAL"}
  #___________________
  def modal (self, context :bpy.types.Context, event :bpy.types.Event) ->set[str]:
    action = look_action(self.key, event.type, event.value)
    if action == "FINISH":
      context.window.cursor_warp(*self.start)
      context.window.cursor_modal_restore()
      return {"FINISHED"}
    if action == "CONSUME": return {"RUNNING_MODAL"}
    if action == "PASS": return {"PASS_THROUGH"}
    mouse     = (event.mouse_x, event.mouse_y)
    right, up = delta_get(mouse, self.last)
    self.last = mouse
    if right == 0 and up == 0: return {"RUNNING_MODAL"}
    region = context.region_data
    view_look(region, look_get(region.view_rotation, right, up, look_angle(preferences_get(context).look_sensitivity)))
    context.area.tag_redraw()
    return {"RUNNING_MODAL"}


#_______________________________________
# @section Camera: Scroll
#_____________________________
class CameraScroll (bpy.types.Operator):
  bl_idname  = ids.camera_scroll
  bl_label   = "Scroll Camera"
  forward    : bpy.props.BoolProperty(name="Forward", default=True)
  #___________________
  @classmethod
  def poll (cls, context :bpy.types.Context) ->bool:
    return view_poll(context)
  #___________________
  def execute (self, context :bpy.types.Context) ->set[str]:
    preferences = preferences_get(context)
    region      = context.region_data
    view_move(region, offset_get(region.view_rotation, "FORWARD" if self.forward else "BACK", preferences.move_speed * preferences.scroll_speed))
    return {"FINISHED"}


#_______________________________________
# @section Camera: Speed
#_____________________________
class CameraSpeed (bpy.types.Operator):
  bl_idname  = ids.camera_speed
  bl_label   = "Change Camera Speed"
  faster     : bpy.props.BoolProperty(name="Faster", default=True)
  #___________________
  def execute (self, context :bpy.types.Context) ->set[str]:
    preferences = preferences_get(context)
    preferences.move_speed = speed_next(preferences.move_speed, self.faster, preferences.move_speed_factor)
    return {"FINISHED"}
