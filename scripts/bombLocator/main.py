import maya.cmds as cmds
import maya.mel as mel
import bombLocator.lib as lib

# todo
# - check if the source is driven by something (attr connection, constraints) on locatorDriver()

@lib.tempSceneState
def createLocator(sels, anim=0):
    locs = []
    
    # if nothing is selected, create a single locator at the origin and exit.
    if not sels:
        cmds.warning('Nothing is selected. Creating a locator at the origin instead.')
        loc = lib.generateLocator(source = '')
        locs.append(loc)
        return locs

    # create a static locator if time range wasn't selected.
    for sel in sels:
        loc = lib.generateLocator(source = sel)
        locs.append(loc)

        # align with selection
        if lib.isComponent(sels):
            cmds.xform(loc, ws=1, t=lib.getComponentCenter(sel))
        else:
            cmds.xform(loc, ws=1, t=cmds.xform(sel, q=1, ws=1, t=1))
            cmds.xform(loc, ws=1, ro=cmds.xform(sel, q=1, ws=1, ro=1))

    cmds.select(locs)

    # snap locator(s) to the selection for the playback range.
    if anim:
        pairedSelection = []

        for loc in locs:
            cmds.setKeyframe(loc + '.t', loc + '.r')
            source = lib.getSource(loc)
            pairedSelection.append([source, loc])

        for pair in pairedSelection:
            if lib.isComponent(pair[0]):
                for f in range(lib.getPlaybackRange()[0], lib.getPlaybackRange()[1] + 1):
                    cmds.currentTime(f)
                    transform = lib.getComponentCenter(pair[0])
                    cmds.xform(pair[1], ws=1, t=transform)
                    # needs to find a normal direction for components before implementing this
                    #rotation = cmds.xform(pair[0], q=1, ws=1, ro=1)
                    #cmds.xform(pair[1], ws=1, ro=rotation)
                    cmds.setKeyframe(f'{pair[1]}.t')
                    #cmds.setKeyframe(f'{pair[1]}.r')
            else:
                cmds.delete(pair[1], constraints=1)
                cmds.parentConstraint(pair[0], pair[1], mo=0)
                cmds.bakeResults(pair[1], time=lib.getPlaybackRange(), sb=1, sm=0, pok=1)
                cmds.delete(pair[1], constraints=1)

        cmds.filterCurve(locs)

    return locs

@lib.tempSceneState
def locatorDriver():
    sels = cmds.ls(sl=1, fl=1)
    
    for sel in sels:
        # error handling
        if lib.isValidBombLocator(sel) == 0:
            cmds.warning(f'{sel} is not a valid bombLocator. Aborting.')
            return 0
        
        source = lib.getSource(sel)

        if lib.isComponent([source]):
            cmds.warning(f"{sel}'s source {source} is component. Aborting parenting.")
            return 0

        if lib.isTranslationLocked(source):
            cmds.warning(f'Translation of {source} is locked. Skipping to apply pointConstraint.')
        else:
            cmds.pointConstraint(sel, source)
            print(f'Applied pointConstraint {sel} -> {source}')

        if lib.isRotationLocked(source):
            cmds.warning(f'Rotation of {source} is locked. Skipping to apply orientConstraint.')
        else:
            cmds.orientConstraint(sel, source)
            print(f'Applied orientConstraint {sel} -> {source}')

@lib.tempSceneState
def reparentLocator(toWorld=0):
    sels = cmds.ls(sl=1, fl=1)
    
    # error handling for selection
    if not sels:
        cmds.warning('Nothing is selected. Aborting.')
        return 0
    if len(sels) <= 1 and toWorld == 0:
        cmds.warning(f'Not enough objects selected for reparenting.')
        return 0
    if len(sels) == 1:
        # skip if there's only one selection and the mode is set to world.
        if toWorld == 1:
            pass
    else:
        for obj in sels:
            # skip for last object as the last object CAN be non bombLocator
            if obj != sels[-1]:
                if lib.isValidBombLocator(obj) == 0:
                    cmds.warning(f'{obj} is not a valid bombLocator. Aborting reparenting.')
                    return 0

    if toWorld:
        for obj in sels:
            if lib.isValidBombLocator(obj) == 0:
                cmds.warning(f'{obj} is not a valid bombLocator. Aborting reparenting.')
                return 0
    else:
        parentObject = sels[-1]
        sels = sels[:-1]

    for sel in sels:
        tempLocs = createLocator([sel], anim=1)
        locatorDriver()
        if toWorld:
            cmds.parent(sel, world=1)
        else:
            cmds.parent(sel, parentObject)
        # bake, simulation off, preserve outside keys on.
        cmds.bakeResults(sel, time=lib.getPlaybackRange(), sb=1, sm=0, pok=1)
        cmds.filterCurve(sel)

        cmds.delete(tempLocs)

@lib.tempSceneState
def deleteLocator(bake=0):
    sels = cmds.ls(sl=1, fl=1)
    
    for sel in sels:
        if lib.isValidBombLocator(sel):
            source = cmds.getAttr(f'{sel}.source')
            if cmds.objExists(source):
                children = cmds.listRelatives(sel, c=1, type='transform')
                if children:
                    ret = cmds.confirmDialog(m=f'bombLocator {sel} has child node. Are you sure you want to bake bombLocator and delete?\n\nWarning: This will remove everything below {sel}', button=['Yes', 'Cancel'])
                    if ret == 'Yes':
                        cmds.bakeResults(source, time=lib.getPlaybackRange(), sb=1, sm=0, pok=1)
                        cmds.delete(sel)
                    else:
                        pass
                else:
                    cmds.bakeResults(source, time=lib.getPlaybackRange(), sb=1, sm=0, pok=1)
                    cmds.delete(sel)
            else:
                print(f"{sel}'s source object: {source} cannot be found. Skipping baking and deleting.")
    
@lib.tempSceneState
def updateLocator():
    sels = cmds.ls(sl=1, fl=1)
    
    for sel in sels:
        if lib.isValidBombLocator(sel):
            pairedSelection = []
            
            for loc in sels:
                source = cmds.getAttr(loc + '.source')
                
                if not cmds.objExists(source):
                    cmds.warning(f"{loc}'s source {source} cannot be found. Aborting updating.")
                    return 0

                cmds.setKeyframe(loc + '.t', loc + '.r')
                pairedSelection.append([source, loc])

            for pair in pairedSelection:
                if lib.isComponent(pair[0]):
                    for f in range(lib.getPlaybackRange()[0], lib.getPlaybackRange()[1] + 1):
                        cmds.currentTime(f)
                        transform = lib.getComponentCenter(pair[0])
                        cmds.xform(pair[1], ws=1, t=transform)
                        # needs to find a normal direction for components before implementing this
                        #rotation = cmds.xform(pair[0], q=1, ws=1, ro=1)
                        #cmds.xform(pair[1], ws=1, ro=rotation)
                        cmds.setKeyframe(f'{pair[1]}.t')
                        #cmds.setKeyframe(f'{pair[1]}.r')
                else:
                    cmds.delete(pair[1], constraints=1)
                    cmds.parentConstraint(pair[0], pair[1], mo=0)
                    cmds.bakeResults(pair[1], time=lib.getPlaybackRange(), sb=1, sm=0, pok=1)
                    cmds.delete(pair[1], constraints=1)

                cmds.filterCurve(pair[1])

def selectBombLocator():
    cmds.select(lib.getBombLocator())
