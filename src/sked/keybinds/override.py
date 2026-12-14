#:_________________________________________________________________
#  sked  |  Copyright (C) Ivan Mar (sOkam!)  |  GPL-3.0-or-later  :
#:_________________________________________________________________
# @defs std
from typing import Self
# @deps blender
import bpy
# @deps sked
from ..console.log import echo
from .. import cfg
from .. import ids


def keys_from(target, name):
  for keymap in target.keymaps:
    yield f"\n[{name}] -> {keymap.name}\n"
    for key in keymap.keymap_items:
      yield f"  {key.type} -> {key.idname}\n"

class KeybindsOverride (bpy.types.Operator):
  bl_idname   = ids.keybinds_override
  bl_label    = "TEST Button"
  bl_category = cfg.name.short

  def execute (self :Self, context :bpy.types.Context):
    echo("Hello From Operator ....1234")
    # keys_groups  = bpy.context.window_manager.keyconfigs
    # keys_user    = keys_groups.user
    # keys_addon   = keys_groups.addon
    # keys_default = keys_groups.default
    #
    #
    # for key in keys_from(keys_user, "user"):
    #   echo(key)
    #
    # for key in keys_from(keys_addon, "addon"):
    #   echo(key)
    #
    # for key in keys_from(keys_default, "default"):
    #   echo(key)
    #
    #
    # lines = []
    # lines.extend(keys_from(keys_user, "user"))
    # lines.extend(keys_from(keys_addon, "addon"))
    # lines.extend(keys_from(keys_default, "default"))
    #
    # filepath = "test.keybinds.txt"
    # with open(filepath, 'w') as f:
    #   f.writelines(lines)
    return {'FINISHED'}

