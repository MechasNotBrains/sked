#:_________________________________________________________________
#  sked  |  Copyright (C) Ivan Mar (sOkam!)  |  GPL-3.0-or-later  :
#:_________________________________________________________________
import importlib
import types
import addon_utils
import bpy

repo = "sked_test"
name = "bl_ext." + repo + ".sked"


def module_get () ->types.ModuleType:
  return importlib.import_module(name)


def enabled () ->bool:
  return name in bpy.context.preferences.addons


def disable () ->None:
  addon_utils.disable(name, default_set=True)


def enable () ->None:
  addon_utils.enable(name, default_set=True)

