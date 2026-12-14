#:_________________________________________________________________
#  sked  |  Copyright (C) Ivan Mar (sOkam!)  |  GPL-3.0-or-later  :
#:_________________________________________________________________
# @deps std
import sys
import pathlib
import unittest
# @deps blender
import bpy

tests_dir = pathlib.Path(__file__).parent
sys.path.insert(0, str(tests_dir))

import extension


def arguments_get() -> list[str]:
  if "--" not in sys.argv:
    return []
  return sys.argv[sys.argv.index("--") + 1:]


def repo_create(directory: pathlib.Path) -> None:
  directory.mkdir(parents=True, exist_ok=True)
  repos = bpy.context.preferences.extensions.repos
  for repo in repos:
    if repo.module != extension.repo:
      continue
    repos.remove(repo)
  repos.new(name=extension.repo, module=extension.repo, custom_directory=str(directory), source="USER")


def package_install(package: pathlib.Path) -> None:
  result = bpy.ops.extensions.package_install_files(filepath=str(package), repo=extension.repo, enable_on_install=True)
  if result != {"FINISHED"}:
    raise RuntimeError(f"sked: failed to install {package}")


def main() -> None:
  arguments = arguments_get()
  if len(arguments) != 2:
    raise SystemExit("usage: run.py -- <package.zip> <repo_dir>")
  repo_create(pathlib.Path(arguments[1]).resolve())
  package_install(pathlib.Path(arguments[0]).resolve())
  suite = unittest.defaultTestLoader.discover(str(tests_dir), pattern="test_*.py")
  outcome = unittest.TextTestRunner(verbosity=2).run(suite)
  if not outcome.wasSuccessful():
    sys.exit(1)


main()
