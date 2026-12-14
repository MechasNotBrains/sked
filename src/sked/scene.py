#:_________________________________________________________________
#  sked  |  Copyright (C) Ivan Mar (sOkam!)  |  GPL-3.0-or-later  :
#:_________________________________________________________________
# @deps blender
import bpy
import numpy
from mathutils import Matrix, Vector


#_______________________________________
# @section Scene: Types
#_____________________________
Bounds = tuple[Vector, Vector]


#_______________________________________
# @section Scene: Create
#_____________________________
box_faces = ((0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3))
#___________________
def box_create (scene :bpy.types.Scene, name :str, location :tuple[float, float, float], half :float) ->bpy.types.Object:
  corners = [(x, y, z) for x in (-half, half) for y in (-half, half) for z in (-half, half)]
  mesh    = bpy.data.meshes.new(name)
  mesh.from_pydata(corners, [], box_faces)
  mesh.update()
  result  = bpy.data.objects.new(name, mesh)
  scene.collection.objects.link(result)
  result.location = location
  return result
#___________________
def empty_create (scene :bpy.types.Scene, name :str, location :tuple[float, float, float]) ->bpy.types.Object:
  result = bpy.data.objects.new(name, None)
  scene.collection.objects.link(result)
  result.location = location
  return result
#___________________
def instance_create (entry :bpy.types.Object) ->bpy.types.Object:
  result = entry.copy()
  for collection in entry.users_collection: collection.objects.link(result)
  for child in entry.children:
    held = instance_create(child)
    held.parent = result
    held.matrix_parent_inverse = child.matrix_parent_inverse.copy()
  return result


#_______________________________________
# @section Scene: Bounds
#_____________________________
def vertices_get (entry :bpy.types.Object, space :Matrix) ->list[Vector]:
  bpy.context.view_layer.update()
  result = []
  for held in [entry] + list(entry.children_recursive):
    if held.type != "MESH": continue
    placed = space @ held.matrix_world
    result.extend([placed @ vertex.co for vertex in held.data.vertices])
  return result
#___________________
def bounds_points (points :list[Vector]) ->Bounds|None:
  if len(points) == 0: return None
  lowest  = Vector([min(point[axis] for point in points) for axis in range(3)])
  highest = Vector([max(point[axis] for point in points) for axis in range(3)])
  return (lowest, highest)
#___________________
def bounds_world (entry :bpy.types.Object) ->Bounds|None:
  return bounds_points(vertices_get(entry, Matrix.Identity(4)))
#___________________
def matrix_exact (value :Matrix) ->numpy.ndarray:
  return numpy.array([list(row) for row in value], dtype=numpy.float64)
#___________________
def relative_get (held :bpy.types.Object, entry :bpy.types.Object) ->numpy.ndarray:
  result  = numpy.identity(4, dtype=numpy.float64)
  current = held
  while current is not None and current != entry:
    result  = matrix_exact(current.matrix_local) @ result
    current = current.parent
  return result
#___________________
def vertices_local (entry :bpy.types.Object) ->numpy.ndarray:
  bpy.context.view_layer.update()
  result = []
  for held in [entry] + list(entry.children_recursive):
    if held.type != "MESH": continue
    relative = relative_get(held, entry)
    for vertex in held.data.vertices: result.append((relative @ numpy.array((*vertex.co, 1.0), dtype=numpy.float64))[0:3])
  return numpy.array(result, dtype=numpy.float64)
#___________________
def bounds_local (entry :bpy.types.Object) ->Bounds|None:
  vertices = vertices_local(entry)
  if len(vertices) == 0: return None
  return (Vector(vertices.min(axis=0)), Vector(vertices.max(axis=0)))
#___________________
def corners_local (entry :bpy.types.Object) ->list[tuple[float, float, float]]:
  vertices = vertices_local(entry)
  if len(vertices) == 0: return []
  lowest  = vertices.min(axis=0)
  highest = vertices.max(axis=0)
  return [(float(x), float(y), float(z)) for x in (lowest[0], highest[0]) for y in (lowest[1], highest[1]) for z in (lowest[2], highest[2])]
#___________________
def corners_world (entry :bpy.types.Object) ->list[Vector]:
  return [entry.matrix_world @ Vector(corner) for corner in corners_local(entry)]
