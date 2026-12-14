#:_________________________________________________________________
#  sked  |  Copyright (C) Ivan Mar (sOkam!)  |  GPL-3.0-or-later  :
#:_________________________________________________________________
import bpy


class Settings (bpy.types.PropertyGroup):
  grid_pick : bpy.props.IntProperty(name="Grid Base", default=3, min=0)
  grid_step : bpy.props.FloatProperty(name="Grid Step", default=64, min=1)


def register () ->None:
  bpy.types.Scene.sked = bpy.props.PointerProperty(type=Settings)


def unregister () ->None:
  del bpy.types.Scene.sked

