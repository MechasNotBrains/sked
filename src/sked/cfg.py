#:_________________________________________________________________
#  sked  |  Copyright (C) Ivan Mar (sOkam!)  |  GPL-3.0-or-later  :
#:_________________________________________________________________
from .base import Name

#_______________________________________
# @section Package Information
#_____________________________
id     = "sked"
module = __package__ or id
name   = Name(
  id,                 # Short
  id,                 # Long
  str.capitalize(id)) # Human

prefix = name.short+" | "

