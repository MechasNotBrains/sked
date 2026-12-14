#:_________________________________________________________________
#  sked  |  Copyright (C) Ivan Mar (sOkam!)  |  GPL-3.0-or-later  :
#:_________________________________________________________________
# @deps stdlib
import importlib
import inspect
import pkgutil
import typing
from pathlib import Path
# @deps blender
import bpy


#_______________________________________
# @section Blender: Global State
#_____________________________
__all__         = ("init", "register", "unregister",)
blender_version = typing.cast(typing.Tuple[int, int, int], bpy.app.version)
modules         = None
ordered_classes = None


#_______________________________________
# @section Blender: Import Sub-modules
#_____________________________
def iter_submodule_names(path, root=""):
  for _, module_name, is_package in pkgutil.iter_modules([str(path)]):
    if is_package:
      sub_path = path / module_name
      sub_root = root + module_name + "."
      yield from iter_submodule_names(sub_path, sub_root)
    else:
      yield root + module_name
#___________________
def iter_submodules(path, package_name):
  for name in sorted(iter_submodule_names(path)):
    yield importlib.import_module("." + name, package_name)
#___________________
def get_all_submodules(directory, package_name):
  return list(iter_submodules(directory, package_name))


#_______________________________________
# @section Blender: Register Classes
#_____________________________
def get_register_base_types():
  return set(getattr(bpy.types, name) for name in [
    "Panel",            "Operator",     "PropertyGroup",
    "AddonPreferences", "Header",       "Menu",
    "Node",             "NodeSocket",   "NodeTree",
    "UIList",           "RenderEngine",
    "Gizmo",            "GizmoGroup",
  ])
#___________________
def iter_classes_in_module(module):
  for value in module.__dict__.values():
    if inspect.isclass(value):
      yield value
#___________________
def get_classes_in_modules(modules):
  classes = set()
  for module in modules:
    for cls in iter_classes_in_module(module):
      classes.add(cls)
  return classes
#___________________
def iter_my_classes(modules):
  base_types = get_register_base_types()
  for cls in get_classes_in_modules(modules):
    if any(base in base_types for base in cls.__bases__):
      if not getattr(cls, "is_registered", False):
        yield cls
#___________________
def iter_my_deps_from_parent_id(cls, my_classes_by_idname):
  if bpy.types.Panel in cls.__bases__:
    parent_idname = getattr(cls, "bl_parent_id", None)
    if parent_idname is not None:
      parent_cls = my_classes_by_idname.get(parent_idname)
      if parent_cls is not None:
        yield parent_cls
#___________________
def get_dependency_from_annotation(value):
  if blender_version >= (2, 93):
    if isinstance(value, bpy.props._PropertyDeferred):  # type: ignore
      return value.keywords.get("type")
  else:
    if isinstance(value, tuple) \
       and len(value) == 2      \
       and value[0] in (bpy.props.PointerProperty, bpy.props.CollectionProperty):
      return value[1]["type"]
  return None
#___________________
def iter_my_deps_from_annotations(cls, my_classes):
  for value in typing.get_type_hints(cls, {}, {}).values():
    dependency = get_dependency_from_annotation(value)
    if dependency is None:
      continue
    if dependency in my_classes:
      yield dependency
#___________________
def iter_my_register_deps(cls, my_classes, my_classes_by_idname):
  yield from iter_my_deps_from_annotations(cls, my_classes)
  yield from iter_my_deps_from_parent_id(cls, my_classes_by_idname)
#___________________
def get_register_deps_dict(modules):
  my_classes           = set(iter_my_classes(modules))
  my_classes_by_idname = { cls.bl_idname: cls for cls in my_classes if hasattr(cls, "bl_idname")}
  deps_dict            = {}
  for cls in my_classes:
    deps_dict[cls] = set(iter_my_register_deps(cls, my_classes, my_classes_by_idname))
  return deps_dict
#___________________
def toposort (deps_dict):
  """Find the order in which to sort dependencies"""
  sorted_list = []
  sorted_values = set()
  while len(deps_dict) > 0:
    unsorted = []
    for value, deps in deps_dict.items():
      if len(deps) == 0:
        sorted_list.append(value)
        sorted_values.add(value)
      else:
        unsorted.append(value)
    deps_dict = {value: deps_dict[value] - sorted_values for value in unsorted}
  return sorted_list
#___________________
def get_ordered_classes_to_register(modules):
  return toposort(get_register_deps_dict(modules))


#_______________________________________
# @section Blender: Register Addon
#_____________________________
def init():
  global modules
  global ordered_classes
  if bpy is None or bpy.app is None or bpy.app.version is None:
    return
  modules         = get_all_submodules(Path(__file__).parent, __package__)
  ordered_classes = get_ordered_classes_to_register(modules)
#___________________
def register():
  if ordered_classes is not None:
    for cls in ordered_classes:
      bpy.utils.register_class(cls)
  if modules is not None:
    for module in modules:
      if module.__name__ == __name__:
        continue
      if hasattr(module, "register"):
        module.register()
#___________________
def unregister():
  if ordered_classes is not None:
    for cls in reversed(ordered_classes):
      bpy.utils.unregister_class(cls)
  if modules is not None:
    for module in modules:
      if module.__name__ == __name__:
        continue
      if hasattr(module, "unregister"):
        module.unregister()

