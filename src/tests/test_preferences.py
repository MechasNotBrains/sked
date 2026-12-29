#:_________________________________________________________________
#  sked  |  Copyright (C) Ivan Mar (sOkam!)  |  GPL-3.0-or-later  :
#:_________________________________________________________________
# @deps std
import unittest
# @deps blender
import bpy
# @deps sked.tests
import extension


#_______________________________________
# @section Preferences: Addon
#_____________________________
class Addon(unittest.TestCase):
  def test_preferences_registered (self) ->None:
    addon = bpy.context.preferences.addons[extension.name]
    self.assertIsNotNone(addon.preferences)


#_______________________________________
# @section Preferences: Keybinds
#_____________________________
class Keybinds(unittest.TestCase):
  def test_every_bind_is_editable (self) ->None:
    keymap = extension.module_get().keybinds.keymap
    editable = keymap.user_items()
    self.assertEqual(len(editable), len(keymap.registered))
    for (_, item), (user_keymap, user_item) in zip(keymap.registered, editable):
      self.assertIsNotNone(user_item)
      self.assertEqual(user_item.idname, item.idname)
      self.assertEqual(user_item.type, item.type)

  def test_user_edit_survives_layout_switch (self) ->None:
    preferences = bpy.context.preferences.addons[extension.name].preferences
    keymap = extension.module_get().keybinds.keymap
    _, user_item = keymap.user_items()[0]
    original = user_item.type
    user_item.type = "K"
    try:
      preferences.keyboard = "COLEMAK_DH"
      preferences.keyboard = "QWERTY"
      _, user_item = keymap.user_items()[0]
      self.assertEqual(user_item.type, "K")
    finally:
      preferences.keyboard = "QWERTY"
      _, user_item = keymap.user_items()[0]
      user_item.type = original

  def test_user_edit_survives_blender_mode (self) ->None:
    preferences = bpy.context.preferences.addons[extension.name].preferences
    keymap = extension.module_get().keybinds.keymap
    _, user_item = keymap.user_items()[0]
    original = user_item.type
    user_item.type = "K"
    try:
      preferences.blender_mode = True
      preferences.blender_mode = False
      _, user_item = keymap.user_items()[0]
      self.assertEqual(user_item.type, "K")
    finally:
      preferences.blender_mode = False
      _, user_item = keymap.user_items()[0]
      user_item.type = original

  def test_user_edit_survives_reenable (self) ->None:
    keymap = extension.module_get().keybinds.keymap
    _, user_item = keymap.user_items()[0]
    original = user_item.type
    user_item.type = "K"
    try:
      extension.disable()
      extension.enable()
      keymap = extension.module_get().keybinds.keymap
      _, user_item = keymap.user_items()[0]
      self.assertEqual(user_item.type, "K")
    finally:
      keymap = extension.module_get().keybinds.keymap
      _, user_item = keymap.user_items()[0]
      user_item.type = original
