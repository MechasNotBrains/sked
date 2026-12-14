#:_________________________________________________________________
#  sked  |  Copyright (C) Ivan Mar (sOkam!)  |  GPL-3.0-or-later  :
#:_________________________________________________________________
# @defs std
from typing import Self
# @deps blender
import bpy
# @deps sked
from .. import cfg
from .. import ids


class HelloPanel (bpy.types.Panel):
  bl_label       = cfg.prefix+"Hello Panel"
  bl_idname      = ids.ui_HelloPanel
  bl_space_type  = "VIEW_3D"
  bl_region_type = "UI"
  bl_category    = cfg.name.short

  def draw(self :Self, context :bpy.types.Context) ->None:
    layout = self.layout
    layout.label(text="Hello "+cfg.name.human+"!" + " ... ")
    layout.operator(ids.keybinds_override)

