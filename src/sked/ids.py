#:_________________________________________________________________
#  sked  |  Copyright (C) Ivan Mar (sOkam!)  |  GPL-3.0-or-later  :
#:_________________________________________________________________
# @deps sked
from . import cfg


#_______________________________________
# @section Extension
#_____________________________
extension               = cfg.id
partial_extension_class = str.upper(extension)+"_"


#_______________________________________
# @section UI Module
#_____________________________
partial_ui_panel_T = partial_extension_class+"PT_"
ui_HelloPanel      = partial_ui_panel_T+"HelloPanel"


#_______________________________________
# @section Keybinds Module
#_____________________________
# Base IDs
keybinds_base     = "keybinds"
keybinds_override = "override"
keybinds_test     = "test"
#___________________
# Partials
partial_keybinds  = extension+"."+keybinds_base+"_"
# Operators
keybinds_test     = partial_keybinds + keybinds_test
keybinds_override = partial_keybinds + keybinds_override


#_______________________________________
# @section Grid
#_____________________________
# Partials
partial_grid    = extension+".grid_"
grid_step_set   = partial_grid + "step_set"
grid_base_cycle = partial_grid + "base_cycle"


#_______________________________________
# @section Selection
#_____________________________
# Partials
partial_selection   = extension+".selection_"
selection_translate = partial_selection + "translate"
selection_rotate    = partial_selection + "rotate"
selection_resize    = partial_selection + "resize"
selection_duplicate = partial_selection + "duplicate"
selection_mirror    = partial_selection + "mirror"
selection_group     = partial_selection + "group"
selection_ungroup   = partial_selection + "ungroup"
selection_unlink    = partial_selection + "unlink"


#_______________________________________
# @section Camera
#_____________________________
partial_camera = extension+".camera_"
camera_move    = partial_camera + "move"
camera_look    = partial_camera + "look"
camera_scroll  = partial_camera + "scroll"
camera_speed   = partial_camera + "speed"

