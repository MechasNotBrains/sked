#:_________________________________________________________________
#  sked  |  Copyright (C) Ivan Mar (sOkam!)  |  GPL-3.0-or-later  :
#:_________________________________________________________________
# @deps blender
import bpy
from mathutils import Matrix
# @deps sked
from . import ids
from . import transform


#_______________________________________
# @section Group: Parenting
#_____________________________
def parent_set (entry :bpy.types.Object, parent :bpy.types.Object|None) ->None:
  exact = transform.exact_get(entry)
  entry.parent                = parent
  entry.matrix_parent_inverse = Matrix.Identity(4)
  bpy.context.view_layer.update()
  transform.exact_set(entry, exact)


#_______________________________________
# @section Group: Create
#_____________________________
def group_create (members :list[bpy.types.Object]) ->bpy.types.Object|None:
  if len(members) == 0: return None
  owner  = members[0].parent
  result = bpy.data.objects.new("Group", None)
  for collection in members[0].users_collection: collection.objects.link(result)
  result.parent = owner
  bpy.context.view_layer.update()
  for member in members: parent_set(member, result)
  return result
#___________________
def group_release (group :bpy.types.Object) ->None:
  owner = group.parent
  for child in list(group.children): parent_set(child, owner)
  bpy.data.objects.remove(group)
#___________________
def unlink (entry :bpy.types.Object) ->None:
  for held in [entry] + list(entry.children_recursive):
    if held.data is None: continue
    held.data = held.data.copy()


#_______________________________________
# @section Group: Operators
#_____________________________
class SelectionGroup (bpy.types.Operator):
  bl_idname  = ids.selection_group
  bl_label   = "Group Selection"
  bl_options = {"REGISTER", "UNDO"}
  #___________________
  @classmethod
  def poll (cls, context :bpy.types.Context) ->bool:
    return len(context.selected_objects) > 0
  #___________________
  def execute (self, context :bpy.types.Context) ->set[str]:
    group = group_create(transform.roots_get(context))
    if group is None: return {"CANCELLED"}
    for entry in context.selected_objects: entry.select_set(False)
    group.select_set(True)
    return {"FINISHED"}
#___________________
class SelectionUngroup (bpy.types.Operator):
  bl_idname  = ids.selection_ungroup
  bl_label   = "Ungroup Selection"
  bl_options = {"REGISTER", "UNDO"}
  #___________________
  @classmethod
  def poll (cls, context :bpy.types.Context) ->bool:
    return len(context.selected_objects) > 0
  #___________________
  def execute (self, context :bpy.types.Context) ->set[str]:
    groups = [entry for entry in context.selected_objects if entry.type == "EMPTY"]
    for entry in context.selected_objects: entry.select_set(False)
    for group in groups: group_release(group)
    return {"FINISHED"}
#___________________
class SelectionUnlink (bpy.types.Operator):
  bl_idname  = ids.selection_unlink
  bl_label   = "Unlink Selection"
  bl_options = {"REGISTER", "UNDO"}
  #___________________
  @classmethod
  def poll (cls, context :bpy.types.Context) ->bool:
    return len(context.selected_objects) > 0
  #___________________
  def execute (self, context :bpy.types.Context) ->set[str]:
    for entry in transform.roots_get(context): unlink(entry)
    return {"FINISHED"}
