# sked | Fast Prototyping Editor for Blender
Sked is a Blender extension for Fast Prototyping/Sketching of Level Design geometry.  

## Primary Goal
Blender's default controls make every **individual** action a _multi-step process_:  
- Pick a tool
- Constrain an axis
- Type or drag a value
- Apply the operation
- _(Orbit to check the result)_  

Sked turns each individual transformation into a **single keypress** instead.  


## Disclaimer
> [!WARNING]
> This extension **requires** a big modeling paradigm shift.  
> Sked's paradigm clashes very heavily with standard blender modeling.  
> And this is **by design**.  

This extension does not try to cover all Blender features, or mix into your existing workflow seamlessly.  
The sole focus of this extension is to allow for **Fast Iteration** speed, no matter the cost.  
_Even if this means overriding your keybinds_  
_(it won't delete them, they are accessible with **Blender Mode**)_  


## Installation
Download `sked.zip` from the [latest release](https://github.com/MechasNotBrains/sked/releases/latest).  
Install it from `Edit > Preferences > Get Extensions > Install from Disk`.  


## How to Use
Sked replaces the 3D Viewport controls in Object Mode and Edit Mode. See [Controls](#controls).  
Its current values are in the sidebar: `3D Viewport > Sidebar (N) > Sked`.  
Its settings are in `Edit > Preferences > Add-ons > Sked`. See [Configuration](#configuration).  


## Controls
### Camera
```md
`W` `A` `S` `D`  - Move forward, left, back, right.
`Space`          - Move up.
`Shift+Space`    - Move down.
`RMB` (hold)     - Look around.
`Wheel`          - Move forward/back.
`Shift+Wheel`    - Change the move speed.
`Shift+/`        - Search for an operator.
```

### Transform
Every move is one grid step, along the world axis closest to the view.  
```md
# Move
`Q` `E`              - Move left, right.
`Z` `X`              - Move down, up.
`C` `V`              - Move back, forward.
# Rotate
`Ctrl+Q`  `Ctrl+E`   - Rotate around Z, by the rotate angle (15 degrees by default).
`Ctrl+Z`  `Ctrl+X`   - Rotate around Y.
`Ctrl+C`  `Ctrl+V`   - Rotate around X.
# Scale
`Shift+Q` `Shift+E`  - Shrink, grow sideways to the next grid step.
`Shift+Z` `Shift+X`  - Shrink, grow up.
`Shift+C` `Shift+V`  - Grow, shrink along the view.
# Duplicate
`Alt` + a move key   - Duplicate (linked) the selection one step away.

# Undo/Redo
`Ctrl+R`             - Undo.
`Ctrl+Shift+R`       - Redo.
```

### Grid
```md
`1` `2` `3` `4`         - Set the step to 1/8, 1/4, 1/2 or 1 times the grid base.
`Shift+1` to `Shift+4`  - Set the step to 1, 2, 3 or 4 units.
`Ctrl+1` to `Ctrl+4`    - Set the step to 2, 4, 8 or 16 times the grid base.
`5`                     - Switch to the next grid base (40, 44, 54, 64, 100), and set the step to it.
`Shift+5`               - Switch to the previous grid base, and set the step to it.
```

### Other Operations
```md
# Groups (Object Mode)
`Ctrl+G`        - Group the selection.
`Ctrl+Shift+G`  - Ungroup the selected groups. Their contents stay in place.
`Alt+G`         - Give the selection its own meshes, so editing it stops changing its copies.

# Mirror
`Ctrl+B`        - Mirror the selection sideways.
`Alt+B`         - Mirror the selection upright.
```

## UI
### Sidebar Panel
`3D Viewport > Sidebar (N) > Sked`  
```md
Grid Base     - Current grid base. The arrows switch to the previous or next one.
Grid Step     - Current grid division size. Dynamic and proportional to grid base. Changes value relative to the base size.
Rotate Angle  - Degrees per rotating action.
Move Speed    - Camera movement speed.
Blender Mode  - Switches every Sked keybind off when active.
```


## Configuration
### Defaults
```md
Rotate Angle              - Degrees per rotation. 15 by default.
Camera Move Speed         - Units per second. 256 by default.
Camera Look Sensitivity   - Mouse look speed. 5 by default.
Camera Scroll Speed       - Distance of one wheel step, times the move speed. 0.5 by default.
Camera Move Speed Factor  - How much one `Shift+Wheel` step multiplies or divides the move speed. 2 by default.
Blender Mode              - Blender keybind mode toggle. Ignores every Sked keybind override when active.
Keyboard Layout           - QWERTY or Colemak-DH. (Default: qwerty) Changes the default keybinds from one layout to another.
```

### Customize
> [!NOTE]
> You can change Sked's defaults if you want to, but it is discouraged to do so.  
> The point of Sked's keybinds and actions is how its entire feature set meshes together to create a cohesive workflow.  

Sked provides extensive configuration options to _(manually)_ override its features.  
You can configure all its settings from `Edit > Preferences > Add-ons > Sked`.


## Common Issues
### I dont understand these keybinds
Sked uses an "ergonomic camera centric" layout.  

`WASD` movement is the primary mode of operation.  
Every keybind is chosen to require minimal physical movement  
when resting your left hand on those keys, and your right hand on your mouse.  

This is wildly different to Blender's defaults,  
and is also the primary cause of Sked's paradigm shift.  

If you struggle with this paradigm shift:  
Take some time to go over your current keybind's mental model,  
consider how you would map 3D transformations to a keyboard layout that requires **minimal hand movement**.  

It also might help to realize that Blender uses "word-first" keybinds  
(`R` to **r**otate, `S` to **s**cale, `G` to **g**rab).  
Sked, instead, uses an **ergonomics-first** approach.  

> [!NOTE]
> This mental model is more akin to Trenchbroom's 3D editing actions,  
> which _(like Sked)_ are also built for **fast iterative workflows**.  


### I need Blender keybinds
> Example Situation:  
> You are following a tutorial, but Sked does not map the blender action you need.  

Sked's sidebar panel has a `Blender Mode` toggle.  
You can turn it on to access blender keybinds _(your own, unmodified)_,  
and off again to go back to Sked mode.


### Others
```md
View switches to perspective - Sked camera works in perspective view. Looking around switches an orthographic view to perspective.
Look stops at screen edge    - `Edit > Preferences > Input > Continuous Grab` might be off.
Keyboard mapping is wrong    - Check if `Keyboard Layout` matches your system's keyboard layout.
```

```md
## TODO.Features:
- [ ] Mesh Consolidation/Generation/Editing: https://www.youtube.com/watch?v=mljWBuj0Gho
```

```md
## TODO.Project
- [x] Move to Extension: https://www.youtube.com/watch?v=IVLPQYk0wv4
- [ ] Release Actions: https://www.youtube.com/watch?v=R-PSF2dyBzc
```

```md
## TODO.Readme: Questions to answer
- [x] What problem is `sked` solving
- [x] Who is the user
- [x] Main features of the extension
- [x] Common issues a user may find when using the extension
## Done
- [x] What is the UI of the extension
- [x] Where does the extension show up in Blender
- [x] extension preferences
- [x] controls / keybinds
```
