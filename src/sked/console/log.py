#:_________________________________________________________________
#  sked  |  Copyright (C) Ivan Mar (sOkam!)  |  GPL-3.0-or-later  :
#:_________________________________________________________________
# @deps blender
import bpy

def echo (msg :str) ->None:
  """Print a message to Blender's Python Console"""
  for window in bpy.context.window_manager.windows:
    for area in window.screen.areas:
      if area.type == 'CONSOLE':
        with bpy.context.temp_override(window=window, area=area):
          bpy.ops.console.scrollback_append(text=msg)

