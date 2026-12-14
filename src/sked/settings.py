#:_________________________________________________________________
#  sked  |  Copyright (C) Ivan Mar (sOkam!)  |  GPL-3.0-or-later  :
#:_________________________________________________________________
import bpy
from . import grid


def grid_step_update (settings :bpy.types.PropertyGroup, _context :bpy.types.Context) ->None:
  grid.views_sync(settings.grid_step)


class Settings (bpy.types.PropertyGroup):
  grid_pick : bpy.props.IntProperty(name="Grid Base", default=3, min=0)
  grid_step : bpy.props.FloatProperty(name="Grid Step", default=64, min=1, update=grid_step_update)


def register () ->None:
  bpy.types.Scene.sked = bpy.props.PointerProperty(type=Settings)


def unregister () ->None:
  del bpy.types.Scene.sked

