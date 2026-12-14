#:_________________________________________________________________
#  sked  |  Copyright (C) Ivan Mar (sOkam!)  |  GPL-3.0-or-later  :
#:_________________________________________________________________
import unittest
import bpy
import extension


class Install(unittest.TestCase):
  def test_enabled (self) ->None:
    self.assertTrue(extension.enabled())

  def test_panel_registered (self) ->None:
    self.assertTrue(hasattr(bpy.types, "SKED_PT_HelloPanel"))

  def test_operator_registered (self) ->None:
    self.assertTrue(hasattr(bpy.types, "SKED_OT_keybinds_override"))

  def test_disable_unregisters (self) ->None:
    extension.disable()
    try:
      self.assertFalse(extension.enabled())
      self.assertFalse(hasattr(bpy.types, "SKED_PT_HelloPanel"))
      self.assertFalse(hasattr(bpy.types, "SKED_OT_keybinds_override"))
    finally:
      extension.enable()

  def test_enable_after_disable (self) ->None:
    extension.disable()
    extension.enable()
    self.assertTrue(extension.enabled())
    self.assertTrue(hasattr(bpy.types, "SKED_PT_HelloPanel"))

