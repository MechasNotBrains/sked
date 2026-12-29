#:_________________________________________________________________
#  sked  |  Copyright (C) Ivan Mar (sOkam!)  |  GPL-3.0-or-later  :
#:_________________________________________________________________
# @deps blender
import bpy
# @deps sked
from .. import cfg
from .. import ids
from .. import grid


class Sidebar (bpy.types.Panel):
  bl_label       = cfg.name.human
  bl_idname      = ids.ui_sidebar
  bl_space_type  = "VIEW_3D"
  bl_region_type = "UI"
  bl_category    = cfg.name.human
  #___________________
  def draw (self, context :bpy.types.Context) ->None:
    column = self.layout.column()
    scene  = context.scene
    row    = column.row(align=True)
    row.operator(ids.grid_base_cycle, text="", icon="TRIA_LEFT").backwards = True
    row.label(text="Grid Base: "+str(grid.base_get(scene)))
    row.operator(ids.grid_base_cycle, text="", icon="TRIA_RIGHT").backwards = False
    column.prop(scene.sked, "grid_step")
    preferences = context.preferences.addons[cfg.module].preferences
    column.prop(preferences, "rotate_step")
    column.prop(preferences, "move_speed")
    column.separator()
    column.prop(preferences, "blender_mode")
