# bombLocator

Create a locator that plots out the position/rotation of current selection(s) or the animation thereof, later to be used as a driver of the original object primarily for space switching purposes.

# Installation

Clone this repository and add the path to  `MAYA_MODULE_PATH` in your `Maya.env`. Access the functions directly from your preferred hotkey, or via provided marking menu. Place marking menu file under `maya/xxxx/prefs/markingMenus`.

# Locator Scale

If you so choose to, local scale of locator can be controlled by the optionVar 'bombLocatorScale'.
```
import maya.cmds as cmds
cmds.optionVar(intValue=('bombLocatorScale', 30))
```

# Functions

- Create Static Locator
```
import maya.cmds as cmds
import bombLocator.main
import importlib
importlib.reload(bombLocator.main)
bombLocator.main.createLocator(cmds.ls(sl=1, fl=1), anim=0)
```
- Create Animated Locator
```
import maya.cmds as cmds
import bombLocator.main
import importlib
importlib.reload(bombLocator.main)
bombLocator.main.createLocator(cmds.ls(sl=1, fl=1), anim=1)
```
- Pin to World
```
import maya.cmds as cmds
import bombLocator.main
import importlib
importlib.reload(bombLocator.main)
bombLocator.main.createLocator(cmds.ls(sl=1, fl=1), anim=1)
bombLocator.main.locatorDriver()
```
- Bake and Delete Locator
```
import bombLocator.main
import importlib
importlib.reload(bombLocator.main)
bombLocator.main.deleteLocator()
```
- Reparent
```
import bombLocator.main
import importlib
importlib.reload(bombLocator.main)
bombLocator.main.reparentLocator(toWorld=0)
```
- Reparent to World
```
import bombLocator.main
import importlib
importlib.reload(bombLocator.main)
bombLocator.main.reparentLocator(toWorld=1)
```
- Update Locator
```
import bombLocator.main
import importlib
importlib.reload(bombLocator.main)
bombLocator.main.updateLocator()
```
- Select All Locators
```
import bombLocator.main
import importlib
importlib.reload(bombLocator.main)
bombLocator.main.selectBombLocator()
```

