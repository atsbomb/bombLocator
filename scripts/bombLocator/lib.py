import maya.cmds as cmds
import maya.mel as mel

# CONSTANT
bombLocatorAttributeName = 'bombLocator'

def tempSceneState(func):
    def wrapper(*args, **kwargs):
        # store current time
        currentTime = cmds.currentTime(q=1)

        # store symmetrical modeling mode
        symState = cmds.symmetricModelling(q=1, s=1)
        cmds.symmetricModelling(e=1, s=0)        

        # viewport update suspend
        cmds.refresh(suspend=1)

        # function itself
        ret = func(*args, **kwargs)

        # viewport update resume
        cmds.refresh(suspend=0)

        # restore symmetrical modeling mode
        cmds.symmetricModelling(e=1, s=symState)

        # restore previously saved current time
        cmds.currentTime(currentTime)
        
        return ret
    return wrapper

def getPlaybackRange():
    return (int(cmds.playbackOptions(q=1, min=1)), int(cmds.playbackOptions(q=1, max=1)))

def isTranslationLocked(obj):
    if cmds.getAttr(obj + '.tx', l=1): return 1
    if cmds.getAttr(obj + '.ty', l=1): return 1
    if cmds.getAttr(obj + '.tz', l=1): return 1
    return 0

def isRotationLocked(obj):
    if cmds.getAttr(obj + '.rx', l=1): return 1
    if cmds.getAttr(obj + '.ry', l=1): return 1
    if cmds.getAttr(obj + '.rz', l=1): return 1
    return 0

def isComponent(sels):
    if sels:
        for sel in sels:
            if sel.find('[') != -1:
                return 1
            else:
                pass
        return 0
    return 0

def getComponentCenter(component):
    if 'f[' in component:
        meshDag = component.split('.')[0]
        vertexIndices = cmds.polyInfo(component, faceToVertex=1)[0].split()[2:]
        vertexPos = []
    
        for index in vertexIndices:
            vertexName = f'{meshDag}.vtx[{index}]'
            position = cmds.xform(vertexName, q=1, ws=1, t=1)
            vertexPos.append(position)
        
        if vertexPos:
            centerX = sum(pos[0] for pos in vertexPos) / len(vertexPos)
            centerY = sum(pos[1] for pos in vertexPos) / len(vertexPos)
            centerZ = sum(pos[2] for pos in vertexPos) / len(vertexPos)
            
        return [centerX, centerY, centerZ]
    
    if 'e[' in component:
        xforms = cmds.xform(component, q=1, ws=1, t=1)
        centerPoint = [
            (xforms[0] + xforms[3]) / 2,
            (xforms[1] + xforms[4]) / 2,
            (xforms[2] + xforms[5]) / 2
        ]
        return centerPoint
        
    if 'vtx[' in component:
        return cmds.xform(component, q=1, ws=1, t=1)

def getBombLocator():
    foundLocators = []
    allLocators = cmds.ls(type='locator')
    for loc in allLocators:
        parent = cmds.listRelatives(loc, p=1)[0]
        if cmds.objExists(parent + '.' + bombLocatorAttributeName):
            if cmds.getAttr(parent + '.' + bombLocatorAttributeName) == 'bombLocator':
                foundLocators.append(parent)

    return foundLocators

def isValidBombLocator(obj):
    if cmds.objExists(f'{obj}.{bombLocatorAttributeName}'):
        if cmds.getAttr(f'{obj}.{bombLocatorAttributeName}') == 'bombLocator':
            return 1
    else:
        return 0

def getSource(locator):
    if isValidBombLocator(locator):
        return cmds.getAttr(f'{locator}.source')
    else:
        return 0

def generateLocator(source):
    """ Actual locator generation.Adding meta data for later use. """
    if source == '':
        loc = cmds.spaceLocator()[0]
    else:
        loc = cmds.spaceLocator(n=f'{source}_loc')[0]

    # same rotation order as source, skip if nothing is selected.
    if source:
        if isComponent(source) == 0:
            cmds.setAttr(loc + '.ro', cmds.getAttr(source + '.ro'))
    
    # embed meta data
    if source:
        cmds.addAttr(loc, ln=bombLocatorAttributeName, dt='string')
        cmds.addAttr(loc, ln='source', dt='string')
        cmds.setAttr(f'{loc}.{bombLocatorAttributeName}', 'bombLocator', type='string')
        cmds.setAttr(f'{loc}.source', source, type='string')

    # if optionVar for locator scale was present, set local scale
    if cmds.optionVar(exists='bombLocatorScale'):
        locShape = cmds.listRelatives(loc, s=1)[0]
        scaleValue = cmds.optionVar(q='bombLocatorScale')
        cmds.setAttr(f'{locShape}.localScaleX', scaleValue)
        cmds.setAttr(f'{locShape}.localScaleY', scaleValue)
        cmds.setAttr(f'{locShape}.localScaleZ', scaleValue)

    return loc
