#:_________________________________________________________________
#  sked  |  Copyright (C) Ivan Mar (sOkam!)  |  GPL-3.0-or-later  :
#:_________________________________________________________________
# @deps blender
import bpy
import rna_keymap_ui
# @deps sked
from . import cfg
from .keybinds import keymap


#_______________________________________
# @section Preferences: Addon
#_____________________________
def keymap_update (self, context :bpy.types.Context) ->None:
  keymap.unregister()
  keymap.register()
#___________________
def blender_mode_update (self, context :bpy.types.Context) ->None:
  keymap.active_set(not self.blender_mode)
#___________________
class Preferences (bpy.types.AddonPreferences):
  bl_idname = cfg.module
  blender_mode      : bpy.props.BoolProperty(name="Blender Mode", description="Use Blender keybind mode. Ignores every Sked keybind override when active.", default=False, update=blender_mode_update)
  keyboard          : bpy.props.EnumProperty(name="Keyboard Layout", items=keymap.layout_items, default="QWERTY", update=keymap_update)
  rotate_step       : bpy.props.FloatProperty(name="Rotate Step (degrees)", default=15, min=0, max=360)
  move_speed        : bpy.props.FloatProperty(name="Camera Move Speed", default=256, min=0)
  move_speed_factor : bpy.props.FloatProperty(name="Camera Move Speed Factor", default=2, min=1)
  look_sensitivity  : bpy.props.FloatProperty(name="Camera Look Sensitivity", default=0.005, min=0, precision=4)
  scroll_speed      : bpy.props.FloatProperty(name="Camera Scroll Speed", default=0.5, min=0)
  #___________________
  def draw (self, context :bpy.types.Context) ->None:
    column    = self.layout.column()
    column.prop(self, "blender_mode")
    column.prop(self, "keyboard")
    column.prop(self, "rotate_step")
    column.prop(self, "move_speed")
    column.prop(self, "look_sensitivity")
    column.prop(self, "scroll_speed")
    column.prop(self, "move_speed_factor")
    keyconfig = context.window_manager.keyconfigs.user
    for user_keymap, user_item in keymap.user_items():
      if user_item is None: continue
      column.context_pointer_set("keymap", user_keymap)
      rna_keymap_ui.draw_kmi([], keyconfig, user_keymap, user_item, column, 0)

