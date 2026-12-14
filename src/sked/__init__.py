#:_________________________________________________________________
#  sked  |  Copyright (C) Ivan Mar (sOkam!)  |  GPL-3.0-or-later  :
#:_________________________________________________________________

# Wrap `auto_load` in a try-except block
#  so that we can use hatch's dynamic version detection without failing.
#  See the `[tool.hatch.version]` section in `pyproject.toml`.
try:
  from . import auto_load
  auto_load.init()
  def register():
    auto_load.register()
  def unregister():
    auto_load.unregister()

except ImportError:
  pass

