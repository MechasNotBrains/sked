#:_________________________________________________________________
#  sked  |  Copyright (C) Ivan Mar (sOkam!)  |  GPL-3.0-or-later  :
#:_________________________________________________________________
# @deps std
import math
# @deps blender
import bpy
# @deps sked
from . import ids


#_______________________________________
# @section Grid: Configuration
#_____________________________
bases     = (40, 44, 54, 64, 100)
divisors  = (8, 4, 2, 1)
modifiers = (
  ("NONE",  "None",  "Divide the grid base"),
  ("SHIFT", "Shift", "Use the key number as the step"),
  ("CTRL",  "Ctrl",  "Multiply the grid base"),
)


#_______________________________________
# @section Grid: Step Calculation
#_____________________________
def round_half_away (value :float) ->float:
  return math.copysign(math.floor(abs(value) + 0.5), value)
#___________________
def step_for_key (base :float, key :int, modifier :str) ->float:
  if modifier == "SHIFT": return float(key)
  if modifier == "CTRL" : return base * math.pow(2.0, key)
  index = key - 1 if 1 <= key <= len(divisors) else 0
  return max(1.0, round_half_away(base / divisors[index]))
#___________________
def pick_next (pick :int, backwards :bool) ->int:
  last = len(bases) - 1
  held = min(pick, last)
  if backwards: return last if held == 0 else held - 1
  return 0 if held + 1 > last else held + 1
#___________________
def base_get (scene :bpy.types.Scene) ->float:
  return bases[min(scene.sked.grid_pick, len(bases) - 1)]


#_______________________________________
# @section Grid: Viewport
#_____________________________
def views_sync (step :float) ->None:
  for screen in bpy.data.screens:
    for area in screen.areas:
      for space in area.spaces:
        if space.type != "VIEW_3D": continue
        space.overlay.grid_scale = step
#___________________
def scene_sync (scene :bpy.types.Scene) ->None:
  views_sync(scene.sked.grid_step)
#___________________
def step_apply (scene :bpy.types.Scene, step :float) ->None:
  scene.sked.grid_step = step
#___________________
@bpy.app.handlers.persistent
def load_sync (_file :str) ->None:
  scene_sync(bpy.context.scene)
#___________________
def startup_sync () ->None:
  if bpy.context.scene is None: return None
  scene_sync(bpy.context.scene)
  return None


#_______________________________________
# @section Grid: Registration
#_____________________________
def register () ->None:
  bpy.app.handlers.load_post.append(load_sync)
  bpy.app.timers.register(startup_sync, first_interval=0)
#___________________
def unregister () ->None:
  if load_sync in bpy.app.handlers.load_post: bpy.app.handlers.load_post.remove(load_sync)
  if bpy.app.timers.is_registered(startup_sync): bpy.app.timers.unregister(startup_sync)


#_______________________________________
# @section Grid: Step
#_____________________________
class GridStepSet (bpy.types.Operator):
  bl_idname  = ids.grid_step_set
  bl_label   = "Set Grid Step"
  bl_options = {"REGISTER"}
  key        : bpy.props.IntProperty(name="Key", default=4, min=1, max=4)
  modifier   : bpy.props.EnumProperty(name="Modifier", items=modifiers, default="NONE")
  #___________________
  def execute (self, context :bpy.types.Context) ->set[str]:
    scene = context.scene
    step_apply(scene, step_for_key(base_get(scene), self.key, self.modifier))
    return {"FINISHED"}


#_______________________________________
# @section Grid: Cycle
#_____________________________
class GridBaseCycle (bpy.types.Operator):
  bl_idname  = ids.grid_base_cycle
  bl_label   = "Cycle Grid Base"
  bl_options = {"REGISTER"}
  backwards  : bpy.props.BoolProperty(name="Backwards", default=False)
  #___________________
  def execute (self, context :bpy.types.Context) ->set[str]:
    scene = context.scene
    scene.sked.grid_pick = pick_next(scene.sked.grid_pick, self.backwards)
    step_apply(scene, base_get(scene))
    return {"FINISHED"}

