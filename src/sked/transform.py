#:_________________________________________________________________
#  sked  |  Copyright (C) Ivan Mar (sOkam!)  |  GPL-3.0-or-later  :
#:_________________________________________________________________
# @deps std
import math
from collections.abc import Sequence
# @deps blender
import bpy
import bmesh
import numpy
from mathutils import Matrix, Quaternion, Vector
# @deps sked
from . import cfg
from . import ids
from . import scene


#_______________________________________
# @section Transform: Configuration
#_____________________________
directions = (
  ("LEFT",    "Left",    "Translate left, relative to the view direction"),
  ("RIGHT",   "Right",   "Translate right, relative to the view direction"),
  ("BACK",    "Back",    "Translate back, relative to the view direction"),
  ("FORWARD", "Forward", "Translate forward, relative to the view direction"),
  ("DOWN",    "Down",    "Translate down"),
  ("UP",      "Up",      "Translate up"),
)
axes = (
  ("YAW",   "Yaw",   "Rotate around the world Z axis"),
  ("PITCH", "Pitch", "Rotate around the world X axis"),
  ("ROLL",  "Roll",  "Rotate around the world Y axis"),
)
resize_directions = (
  ("RIGHT",   "Right",   "Resize along the camera right direction"),
  ("FORWARD", "Forward", "Resize along the camera view direction"),
  ("UP",      "Up",      "Resize along the world Z axis"),
)
flat_limit     = 1e-6
grid_tolerance = 0.001
size_minimum   = 1e-4


#_______________________________________
# @section Transform: Axis
#_____________________________
def flatten (value :Vector) ->Vector:
  return Vector((value.x, value.y, 0))
#___________________
def axis_nearest (value :Vector) ->Vector:
  index  = max(range(3), key=lambda axis: (abs(value[axis]), -axis))
  result = Vector((0, 0, 0))
  if value[index] == 0: return result
  result[index] = 1 if value[index] > 0 else -1
  return result
#___________________
def forward_get (view :Quaternion) ->Vector:
  result = flatten(view @ Vector((0, 0, -1)))
  if result.length > flat_limit: return axis_nearest(result)
  return axis_nearest(flatten(view @ Vector((0, 1, 0))))
#___________________
def direction_get (view :Quaternion, direction :str) ->Vector:
  if direction == "RIGHT"  : return axis_nearest(flatten(view @ Vector((1, 0, 0))))
  if direction == "LEFT"   : return -axis_nearest(flatten(view @ Vector((1, 0, 0))))
  if direction == "FORWARD": return forward_get(view)
  if direction == "BACK"   : return -forward_get(view)
  if direction == "UP"     : return Vector((0, 0, 1))
  if direction == "DOWN"   : return Vector((0, 0, -1))
  return Vector((0, 0, 0))
#___________________
def view_get (context :bpy.types.Context) ->Quaternion:
  region = context.region_data
  if not isinstance(region, bpy.types.RegionView3D): return Quaternion()
  return region.view_rotation
#___________________
def rotation_get (axis :str, angle :float) ->numpy.ndarray:
  cosine = math.cos(angle)
  sine   = math.sin(angle)
  if axis == "YAW"  : return numpy.array([[cosine, -sine, 0, 0], [sine, cosine, 0, 0], [0, 0, 1, 0], [0, 0, 0, 1]], dtype=numpy.float64)
  if axis == "PITCH": return numpy.array([[1, 0, 0, 0], [0, cosine, -sine, 0], [0, sine, cosine, 0], [0, 0, 0, 1]], dtype=numpy.float64)
  if axis == "ROLL" : return numpy.array([[cosine, 0, -sine, 0], [0, 1, 0, 0], [sine, 0, cosine, 0], [0, 0, 0, 1]], dtype=numpy.float64)
  return numpy.identity(4, dtype=numpy.float64)
#___________________
def translation_get (offset :Sequence[float]) ->numpy.ndarray:
  result = numpy.identity(4, dtype=numpy.float64)
  result[0:3, 3] = (offset[0], offset[1], offset[2])
  return result


#_______________________________________
# @section Transform: Exact
#_____________________________
exact_key = "sked_matrix"
#___________________
def exact_get (entry :bpy.types.Object) ->numpy.ndarray:
  current = scene.matrix_exact(entry.matrix_world)
  stored  = entry.get(exact_key)
  if stored is None: return current
  result  = numpy.array(stored, dtype=numpy.float64).reshape(4, 4)
  if not numpy.allclose(result, current, rtol=1e-6, atol=1e-6): return current
  return result
#___________________
def exact_set (entry :bpy.types.Object, value :numpy.ndarray) ->None:
  entry[exact_key]   = value.flatten().tolist()
  entry.matrix_world = Matrix(value.tolist())


#_______________________________________
# @section Transform: Pivot
#_____________________________
pivots           :dict[int, int] = {}
pivots_selection :set[int]       = set()
#___________________
def corner_toward_view (corners :list[Vector], right :Vector, forward :Vector, up :Vector) ->int:
  toward = right + forward + up
  return min(range(len(corners)), key=lambda index: (corners[index].dot(toward), index))
#___________________
def pivots_sync (context :bpy.types.Context) ->None:
  selection = {entry.session_uid for entry in context.selected_objects}
  if selection == pivots_selection: return
  pivots.clear()
  pivots_selection.clear()
  pivots_selection.update(selection)
#___________________
def pivot_get (entry :bpy.types.Object, view :Quaternion) ->numpy.ndarray:
  exact   = exact_get(entry)
  corners = scene.corners_local(entry)
  if len(corners) == 0: return exact[0:3, 3].copy()
  if entry.session_uid not in pivots:
    placed = [entry.matrix_world @ Vector(corner) for corner in corners]
    pivots[entry.session_uid] = corner_toward_view(placed, direction_get(view, "RIGHT"), direction_get(view, "FORWARD"), Vector((0, 0, 1)))
  return (exact @ numpy.array((*corners[pivots[entry.session_uid]], 1.0), dtype=numpy.float64))[0:3]


#_______________________________________
# @section Transform: Selection
#_____________________________
def ancestor_selected (entry :bpy.types.Object) ->bool:
  parent = entry.parent
  while parent is not None:
    if parent.select_get(): return True
    parent = parent.parent
  return False
#___________________
def roots_get (context :bpy.types.Context) ->list[bpy.types.Object]:
  return [entry for entry in context.selected_objects if not ancestor_selected(entry)]
#___________________
def world_translate (entry :bpy.types.Object, step :Vector) ->None:
  exact_set(entry, translation_get(step) @ exact_get(entry))
#___________________
def world_rotate (entry :bpy.types.Object, pivot :Vector, rotation :numpy.ndarray) ->None:
  exact_set(entry, translation_get(pivot) @ rotation @ translation_get(-pivot) @ exact_get(entry))
#___________________
def grid_next (size :float, grow :bool, grid :float) ->float:
  tolerance = grid * grid_tolerance
  if grow: return math.floor((size + tolerance) / grid) * grid + grid
  return math.ceil((size - tolerance) / grid) * grid - grid
#___________________
def resize_direction_get (view :Quaternion, direction :str) ->numpy.ndarray:
  if direction == "RIGHT"  : return numpy.array(view @ Vector((1, 0, 0)), dtype=numpy.float64)
  if direction == "FORWARD": return numpy.array(view @ Vector((0, 0, -1)), dtype=numpy.float64)
  return numpy.array((0, 0, 1), dtype=numpy.float64)
#___________________
def world_resize (entry :bpy.types.Object, direction :numpy.ndarray, grow :bool, grid :float) ->None:
  vertices = scene.vertices_local(entry)
  if len(vertices) == 0: return
  exact   = exact_get(entry)
  lowest  = vertices.min(axis=0)
  highest = vertices.max(axis=0)
  scales  = numpy.linalg.norm(exact[0:3, 0:3], axis=0)
  inside  = (exact[0:3, 0:3] / scales).T @ direction
  axis    = int(numpy.argmax(numpy.abs(inside)))
  size    = highest[axis] - lowest[axis]
  if not size > size_minimum: return
  current = size * scales[axis]
  wanted  = max(grid_next(current, grow, grid), grid)
  if not grow and wanted >= current: return
  scaling = numpy.identity(4, dtype=numpy.float64)
  scaling[axis, axis] = wanted / current
  anchor  = numpy.array((0, 0, 0, 1), dtype=numpy.float64)
  anchor[axis] = lowest[axis]
  result  = exact @ scaling
  result[0:3, 3] += (exact @ anchor - result @ anchor)[0:3]
  exact_set(entry, result)
#___________________
def axis_index (value :Vector) ->int:
  return max(range(3), key=lambda axis: (abs(value[axis]), -axis))
#___________________
def mirror_axis_pick (ahead :int, aside :int, upright :bool) ->int:
  if ahead == aside: return (aside + 1) % 3 if upright else aside
  if not upright: return aside
  return 3 - ahead - aside
#___________________
def mirror_axis_get (view :Quaternion, upright :bool) ->int:
  return mirror_axis_pick(axis_index(view @ Vector((0, 0, -1))), axis_index(view @ Vector((1, 0, 0))), upright)
#___________________
def exact_bounds_get (entry :bpy.types.Object) ->tuple[numpy.ndarray, numpy.ndarray]|None:
  vertices = scene.vertices_local(entry)
  if len(vertices) == 0: return None
  exact  = exact_get(entry)
  placed = numpy.array([(exact @ numpy.array((*vertex, 1.0)))[0:3] for vertex in vertices])
  return (placed.min(axis=0), placed.max(axis=0))
#___________________
def selection_middle (entries :list[bpy.types.Object], axis :int) ->float|None:
  bounds = [found for found in (exact_bounds_get(entry) for entry in entries) if found is not None]
  if len(bounds) == 0: return None
  return (min(lowest[axis] for lowest, _ in bounds) + max(highest[axis] for _, highest in bounds)) * 0.5
#___________________
def world_mirror (entry :bpy.types.Object, axis :int, middle :float) ->None:
  pivot = numpy.zeros(3, dtype=numpy.float64)
  pivot[axis] = middle
  flip  = numpy.identity(4, dtype=numpy.float64)
  flip[axis, axis] = -1
  exact_set(entry, translation_get(pivot) @ flip @ translation_get(-pivot) @ exact_get(entry))


#_______________________________________
# @section Transform: Edit
#_____________________________
def editing (context :bpy.types.Context) ->bool:
  return context.mode == "EDIT_MESH"
#___________________
def edit_objects_get (context :bpy.types.Context) ->list[bpy.types.Object]:
  return [entry for entry in context.objects_in_mode if entry.type == "MESH"]
#___________________
def selection_poll (context :bpy.types.Context) ->bool:
  if editing(context): return len(edit_objects_get(context)) > 0
  return len(context.selected_objects) > 0
#___________________
def edit_translate (entry :bpy.types.Object, step :Vector) ->None:
  exact  = exact_get(entry)
  local  = Vector(numpy.linalg.inv(exact[0:3, 0:3]) @ numpy.array(step, dtype=numpy.float64))
  edited = bmesh.from_edit_mesh(entry.data)
  for vertex in edited.verts:
    if not vertex.select: continue
    vertex.co += local
  bmesh.update_edit_mesh(entry.data)
#___________________
edit_pivots :dict[tuple, numpy.ndarray] = {}
#___________________
def edit_pivot_get (entry :bpy.types.Object, selected :list[bmesh.types.BMVert], placed :numpy.ndarray, view :Quaternion) ->numpy.ndarray:
  key = (entry.session_uid, tuple(vertex.index for vertex in selected))
  if key in edit_pivots: return edit_pivots[key]
  lowest  = placed.min(axis=0)
  highest = placed.max(axis=0)
  corners = [numpy.array((x, y, z), dtype=numpy.float64) for x in (lowest[0], highest[0]) for y in (lowest[1], highest[1]) for z in (lowest[2], highest[2])]
  picked  = corner_toward_view([Vector(corner) for corner in corners], direction_get(view, "RIGHT"), direction_get(view, "FORWARD"), Vector((0, 0, 1)))
  edit_pivots.clear()
  edit_pivots[key] = corners[picked]
  return corners[picked]
#___________________
def edit_rotate (entry :bpy.types.Object, rotation :numpy.ndarray, view :Quaternion) ->None:
  exact    = exact_get(entry)
  edited   = bmesh.from_edit_mesh(entry.data)
  selected = [vertex for vertex in edited.verts if vertex.select]
  if len(selected) == 0: return
  placed   = numpy.array([(exact @ numpy.array((*vertex.co, 1.0)))[0:3] for vertex in selected], dtype=numpy.float64)
  pivot    = edit_pivot_get(entry, selected, placed, view)
  inverse  = numpy.linalg.inv(exact)
  turn     = inverse @ translation_get(pivot) @ rotation @ translation_get(-pivot)
  for vertex, world in zip(selected, placed): vertex.co = Vector((turn @ numpy.array((*world, 1.0)))[0:3])
  bmesh.update_edit_mesh(entry.data)
#___________________
def edit_resize (entry :bpy.types.Object, direction :numpy.ndarray, grow :bool, grid :float) ->None:
  exact    = exact_get(entry)
  edited   = bmesh.from_edit_mesh(entry.data)
  selected = [vertex for vertex in edited.verts if vertex.select]
  if len(selected) == 0: return
  scales   = numpy.linalg.norm(exact[0:3, 0:3], axis=0)
  inside   = (exact[0:3, 0:3] / scales).T @ direction
  axis     = int(numpy.argmax(numpy.abs(inside)))
  lowest   = min(vertex.co[axis] for vertex in selected)
  highest  = max(vertex.co[axis] for vertex in selected)
  size     = highest - lowest
  if not size > size_minimum: return
  current  = size * scales[axis]
  wanted   = max(grid_next(current, grow, grid), grid)
  if not grow and wanted >= current: return
  factor   = wanted / current
  for vertex in selected: vertex.co[axis] = lowest + (vertex.co[axis] - lowest) * factor
  bmesh.update_edit_mesh(entry.data)
#___________________
def edit_duplicate (entry :bpy.types.Object, step :Vector) ->None:
  exact    = exact_get(entry)
  local    = Vector(numpy.linalg.inv(exact[0:3, 0:3]) @ numpy.array(step, dtype=numpy.float64))
  edited   = bmesh.from_edit_mesh(entry.data)
  geometry = [vertex for vertex in edited.verts if vertex.select] + [edge for edge in edited.edges if edge.select] + [face for face in edited.faces if face.select]
  if len(geometry) == 0: return
  copies   = bmesh.ops.duplicate(edited, geom=geometry)["geom"]
  for element in geometry: element.select_set(False)
  for element in copies:
    if isinstance(element, bmesh.types.BMVert): element.co += local
    element.select_set(True)
  bmesh.update_edit_mesh(entry.data)
#___________________
def edit_selection_middle (entries :list[bpy.types.Object], axis :int) ->float|None:
  values = []
  for entry in entries:
    exact  = exact_get(entry)
    edited = bmesh.from_edit_mesh(entry.data)
    values.extend((exact @ numpy.array((*vertex.co, 1.0)))[axis] for vertex in edited.verts if vertex.select)
  if len(values) == 0: return None
  return (min(values) + max(values)) * 0.5
#___________________
def edit_mirror (entry :bpy.types.Object, axis :int, middle :float) ->None:
  exact    = exact_get(entry)
  inverse  = numpy.linalg.inv(exact)
  edited   = bmesh.from_edit_mesh(entry.data)
  selected = [vertex for vertex in edited.verts if vertex.select]
  if len(selected) == 0: return
  for vertex in selected:
    world = exact @ numpy.array((*vertex.co, 1.0))
    world[axis] = 2 * middle - world[axis]
    vertex.co = Vector((inverse @ world)[0:3])
  faces = [face for face in edited.faces if all(vertex.select for vertex in face.verts)]
  bmesh.ops.reverse_faces(edited, faces=faces)
  bmesh.update_edit_mesh(entry.data)


#_______________________________________
# @section Transform: Translate
#_____________________________
class SelectionTranslate (bpy.types.Operator):
  bl_idname  = ids.selection_translate
  bl_label   = "Translate Selection"
  bl_options = {"REGISTER", "UNDO"}
  direction  : bpy.props.EnumProperty(name="Direction", items=directions, default="UP")
  #___________________
  @classmethod
  def poll (cls, context :bpy.types.Context) ->bool:
    return selection_poll(context)
  #___________________
  def execute (self, context :bpy.types.Context) ->set[str]:
    step = direction_get(view_get(context), self.direction) * context.scene.sked.grid_step
    if editing(context):
      for entry in edit_objects_get(context): edit_translate(entry, step)
      return {"FINISHED"}
    for entry in roots_get(context): world_translate(entry, step)
    return {"FINISHED"}


#_______________________________________
# @section Transform: Rotate
#_____________________________
class SelectionRotate (bpy.types.Operator):
  bl_idname  = ids.selection_rotate
  bl_label   = "Rotate Selection"
  bl_options = {"REGISTER", "UNDO"}
  axis       : bpy.props.EnumProperty(name="Axis", items=axes, default="YAW")
  reverse    : bpy.props.BoolProperty(name="Reverse", default=False)
  #___________________
  @classmethod
  def poll (cls, context :bpy.types.Context) ->bool:
    return selection_poll(context)
  #___________________
  def execute (self, context :bpy.types.Context) ->set[str]:
    step     = math.radians(context.preferences.addons[cfg.module].preferences.rotate_step)
    rotation = rotation_get(self.axis, -step if self.reverse else step)
    view     = view_get(context)
    if editing(context):
      for entry in edit_objects_get(context): edit_rotate(entry, rotation, view)
      return {"FINISHED"}
    pivots_sync(context)
    for entry in roots_get(context): world_rotate(entry, pivot_get(entry, view), rotation)
    return {"FINISHED"}


#_______________________________________
# @section Transform: Resize
#_____________________________
class SelectionResize (bpy.types.Operator):
  bl_idname  = ids.selection_resize
  bl_label   = "Resize Selection"
  bl_options = {"REGISTER", "UNDO"}
  direction  : bpy.props.EnumProperty(name="Direction", items=resize_directions, default="UP")
  grow       : bpy.props.BoolProperty(name="Grow", default=True)
  #___________________
  @classmethod
  def poll (cls, context :bpy.types.Context) ->bool:
    return selection_poll(context)
  #___________________
  def execute (self, context :bpy.types.Context) ->set[str]:
    direction = resize_direction_get(view_get(context), self.direction)
    grid      = context.scene.sked.grid_step
    if editing(context):
      for entry in edit_objects_get(context): edit_resize(entry, direction, self.grow, grid)
      return {"FINISHED"}
    for entry in roots_get(context): world_resize(entry, direction, self.grow, grid)
    return {"FINISHED"}


#_______________________________________
# @section Transform: Duplicate
#_____________________________
class SelectionDuplicate (bpy.types.Operator):
  bl_idname  = ids.selection_duplicate
  bl_label   = "Duplicate Selection"
  bl_options = {"REGISTER", "UNDO"}
  direction  : bpy.props.EnumProperty(name="Direction", items=directions, default="UP")
  #___________________
  @classmethod
  def poll (cls, context :bpy.types.Context) ->bool:
    return selection_poll(context)
  #___________________
  def execute (self, context :bpy.types.Context) ->set[str]:
    step    = direction_get(view_get(context), self.direction) * context.scene.sked.grid_step
    if editing(context):
      for entry in edit_objects_get(context): edit_duplicate(entry, step)
      return {"FINISHED"}
    sources = roots_get(context)
    clones  = [scene.instance_create(source) for source in sources]
    for source in sources: source.select_set(False)
    for clone in clones:
      world_translate(clone, step)
      clone.select_set(True)
    return {"FINISHED"}


#_______________________________________
# @section Transform: Mirror
#_____________________________
class SelectionMirror (bpy.types.Operator):
  bl_idname  = ids.selection_mirror
  bl_label   = "Mirror Selection"
  bl_options = {"REGISTER", "UNDO"}
  upright    : bpy.props.BoolProperty(name="Upright", default=False)
  #___________________
  @classmethod
  def poll (cls, context :bpy.types.Context) ->bool:
    return selection_poll(context)
  #___________________
  def execute (self, context :bpy.types.Context) ->set[str]:
    axis   = mirror_axis_get(view_get(context), self.upright)
    if editing(context):
      entries = edit_objects_get(context)
      middle  = edit_selection_middle(entries, axis)
      if middle is None: return {"CANCELLED"}
      for entry in entries: edit_mirror(entry, axis, middle)
      return {"FINISHED"}
    roots  = roots_get(context)
    middle = selection_middle(roots, axis)
    if middle is None: return {"CANCELLED"}
    for entry in roots: world_mirror(entry, axis, middle)
    return {"FINISHED"}

