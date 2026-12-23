# Writes Defs/*.xml for both sets.
import os, xml.dom.minidom
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
T = 'Things/Building/StarshipInteriors'
SETS = (('Brushed', 'brushed steel', 398), ('Industrial', 'industrial', 399))

def write(name, body):
    s = '<?xml version="1.0" encoding="utf-8"?>\n<Defs>\n' + body + '\n</Defs>\n'
    xml.dom.minidom.parseString(s.encode())
    open('Defs/' + name, 'w', encoding='utf-8', newline='\n').write(s)

common = '''
  <DesignationCategoryDef>
    <defName>SI_Starship</defName>
    <label>starship</label>
    <order>340</order>
    <specialDesignatorClasses>
      <li>Designator_Cancel</li>
      <li>Designator_Deconstruct</li>
      <li>Designator_RemoveFloor</li>
      <li>StarshipInteriors.Designator_BrushedDecals</li>
      <li>StarshipInteriors.Designator_IndustrialDecals</li>
    </specialDesignatorClasses>
  </DesignationCategoryDef>

  <!-- Flat things set into the floor: walk over them, build over them. -->
  <ThingDef Name="SI_FloorPieceBase" ParentName="BuildingBase" Abstract="True">
    <altitudeLayer>FloorEmplacement</altitudeLayer>
    <passability>Standable</passability>
    <pathCost>0</pathCost>
    <fillPercent>0</fillPercent>
    <clearBuildingArea>false</clearBuildingArea>
    <blockWind>false</blockWind>
    <rotatable>false</rotatable>
    <drawerType>MapMeshOnly</drawerType>
    <designationCategory>SI_Starship</designationCategory>
    <terrainAffordanceNeeded>Light</terrainAffordanceNeeded>
    <statBases>
      <MaxHitPoints>60</MaxHitPoints>
      <WorkToBuild>200</WorkToBuild>
      <Flammability>0</Flammability>
    </statBases>
    <building>
      <isEdifice>false</isEdifice>
      <isInert>true</isInert>
    </building>
  </ThingDef>'''
write('Common.xml', common)

floors, walls, pipes, doors, decals, lights = [], [], [], [], [], []
for i, (Set, word, precedence) in enumerate(SETS):
    order = 100*i
    tex = 'BrushedSteel' if Set == 'Brushed' else 'Iron'
    floors.append(f'''
  <TerrainDef ParentName="FloorBase">
    <defName>SI_{Set}Floor</defName>
    <label>{word} deck</label>
    <description>Continuous {word} deck plating with no tile joints, for the inside of a ship.</description>
    <texturePath>Terrain/Surfaces/StarshipInteriors/{tex}</texturePath>
    <uiIconPath>Terrain/Surfaces/StarshipInteriors/{tex}</uiIconPath>
    <edgeType>Hard</edgeType>
    <renderPrecedence>{precedence}</renderPrecedence>
    <designationCategory>SI_Starship</designationCategory>
    <constructEffect>ConstructMetal</constructEffect>
    <uiOrder>{10 + i}</uiOrder>
    <statBases>
      <WorkToBuild>800</WorkToBuild>
      <Beauty>1</Beauty>
      <Cleanliness>0.2</Cleanliness>
      <CleaningTimeFactor>0.6</CleaningTimeFactor>
    </statBases>
    <costList><Steel>4</Steel></costList>
  </TerrainDef>''')

    walls.append(f'''
  <ThingDef ParentName="Wall">
    <defName>SI_{Set}Wall</defName>
    <label>{word} bulkhead</label>
    <description>A {word} ship wall. It holds up a roof like any other wall.</description>
    <designationCategory>SI_Starship</designationCategory>
    <uiOrder>{20 + i}</uiOrder>
    <graphicData Inherit="False">
      <texPath>{T}/Walls/{Set}Wall_Atlas</texPath>
      <graphicClass>Graphic_Single</graphicClass>
      <linkType>CornerFiller</linkType>
      <linkFlags>
        <li>Wall</li>
        <li>Rock</li>
      </linkFlags>
      <damageData>
        <cornerTL>Damage/Corner</cornerTL>
        <cornerTR>Damage/Corner</cornerTR>
        <cornerBL>Damage/Corner</cornerBL>
        <cornerBR>Damage/Corner</cornerBR>
        <edgeTop>Damage/Edge</edgeTop>
        <edgeBot>Damage/Edge</edgeBot>
        <edgeLeft>Damage/Edge</edgeLeft>
        <edgeRight>Damage/Edge</edgeRight>
      </damageData>
    </graphicData>
    <uiIconPath>{T}/Walls/{Set}Wall_Icon</uiIconPath>
    <uiIconPathsStuff Inherit="False" />
    <stuffCategories Inherit="False" />
    <costStuffCount>0</costStuffCount>
    <costList><Steel>5</Steel></costList>
    <useStuffTerrainAffordance>false</useStuffTerrainAffordance>
    <building>
      <paintable>false</paintable>
      <isAirtight>true</isAirtight>
    </building>
  </ThingDef>''')

    for j, (wide, label, desc, cost) in enumerate((
            (False, 'pipe trench', 'A grated trench of pipes, one tile wide. Lay it in lines; corners, ends and junctions form by themselves.', 2),
            (True, 'wide pipe trench', 'One half of a pipe run. Lay it two tiles wide and the halves form a single run down the middle.', 1))):
        icon = 'wide_icon' if wide else 'pipe_EW'
        pipes.append(f'''
  <ThingDef ParentName="SI_FloorPieceBase">
    <defName>SI_{Set}{'WidePipe' if wide else 'Pipe'}</defName>
    <label>{word} {label}</label>
    <description>{desc}</description>
    <thingClass>StarshipInteriors.Building_Pipe</thingClass>
    <uiOrder>{30 + 2*i + j}</uiOrder>
    <graphicData>
      <texPath>{T}/Pipes/{Set}/{icon}</texPath>
      <graphicClass>Graphic_Single</graphicClass>
      <shaderType>Transparent</shaderType>
    </graphicData>
    <uiIconPath>{T}/Pipes/{Set}/{icon}</uiIconPath>
    <costList><Steel>{cost}</Steel></costList>
    <modExtensions>
      <li Class="StarshipInteriors.PipeExtension">
        <set>{Set}</set>
        <wide>{str(wide).lower()}</wide>
      </li>
    </modExtensions>
  </ThingDef>''')

    for wide, width, cost, work in ((False, 1, 30, 1100), (True, 2, 55, 2000)):
        name = f'{Set}{"Wide" if wide else ""}Door'
        label = f'{word} {"double " if wide else ""}sliding door'
        extra = '''
    <placeWorkers Inherit="False">
      <li>PlaceWorker_MultiCellDoor</li>
    </placeWorkers>''' if wide else ''
        doors.append(f'''
  <ThingDef ParentName="DoorBase">
    <defName>SI_{name}</defName>
    <label>{label}</label>
    <description>A {word} sliding door{' two tiles wide, with two panels to each side' if wide else ''}. It opens quickly when powered and can still be opened by hand.</description>
    <thingClass>StarshipInteriors.Building_StarDoor</thingClass>
    <designationCategory>SI_Starship</designationCategory>
    <uiOrder>{40 + 2*i + wide}</uiOrder>
    <size>({width},1)</size>
    <rotatable>{str(wide).lower()}</rotatable>
    <useBlueprintGraphicAsGhost>{str(wide).lower()}</useBlueprintGraphicAsGhost>
    <graphicData>
      <texPath>{T}/Doors/{name}</texPath>
      <graphicClass>Graphic_Multi</graphicClass>
      <shaderType>Transparent</shaderType>
      <drawSize>({width},1)</drawSize>
      <damageData><enabled>false</enabled></damageData>
    </graphicData>
    <uiIconPath>{T}/Doors/{name}_north</uiIconPath>
    <stuffCategories Inherit="False" />
    <costList><Steel>{cost}</Steel></costList>
    <useStuffTerrainAffordance>false</useStuffTerrainAffordance>
    <statBases>
      <WorkToBuild>{work}</WorkToBuild>
      <MaxHitPoints>{250 if wide else 180}</MaxHitPoints>
      <Flammability>0.3</Flammability>
    </statBases>
    <building Inherit="True">
      <paintable>false</paintable>
      <isAirtight>true</isAirtight>
      <isSupportDoor>{str(wide).lower()}</isSupportDoor>
      <blueprintClass>{'Blueprint_Build' if wide else 'Blueprint_Door'}</blueprintClass>
      <blueprintGraphicData Inherit="False">
        <texPath>{T}/Doors/{name}</texPath>
        <graphicClass>Graphic_Multi</graphicClass>
        <shaderType>EdgeDetect</shaderType>
        <drawSize>({width},1)</drawSize>
      </blueprintGraphicData>
    </building>
    <comps>
      <li Class="CompProperties_Power">
        <compClass>CompPowerTrader</compClass>
        <basePowerConsumption>{80 if wide else 50}</basePowerConsumption>
      </li>
    </comps>{extra}
  </ThingDef>''')

    for k, (key, label) in enumerate((('drain_round', 'round drain'), ('drain_square', 'square drain'), ('drain_slot', 'slot drain'),
            ('vent_grate', 'vent grate'), ('pipe_window', 'pipe window'), ('access_hatch', 'access hatch'), ('round_hatch', 'round hatch'),
            ('floor_socket', 'floor socket'), ('hazard_frame', 'hazard frame'), ('arrow', 'floor arrow'), ('deck_number', 'deck number'))):
        turns = key in ('drain_slot', 'arrow')
        icon = f'{T}/Decals/{Set}_{key}' + ('_east' if turns else '')
        name, desc, comps = label, f'A {label} set flush into the deck. Decoration only.', ''
        rotatable = turns
        if key == 'deck_number':
            name, rotatable, icon = 'deck marking', True, icon + '_icon'
            desc = 'Two painted bars with your own lettering between them, up to 5 characters. Select it and use Rename.'
            comps = f'''
    <comps>
      <li Class="StarshipInteriors.CompProperties_Marking">
        <set>{Set}</set>
      </li>
    </comps>'''
        decals.append(f'''
  <ThingDef ParentName="SI_FloorPieceBase">
    <defName>SI_{Set}_{key}</defName>
    <label>{word} {name}</label>
    <description>{desc}</description>
    <uiOrder>{50 + 20*i + k}</uiOrder>
    <canGenerateDefaultDesignator>false</canGenerateDefaultDesignator>
    <rotatable>{str(rotatable).lower()}</rotatable>
    <graphicData>
      <texPath>{T}/Decals/{Set}_{key}</texPath>
      <graphicClass>{'Graphic_Multi' if turns else 'Graphic_Single'}</graphicClass>
      <shaderType>Transparent</shaderType>
    </graphicData>
    <uiIconPath>{icon}</uiIconPath>
    <costList><Steel>3</Steel></costList>{comps}
  </ThingDef>''')

    glow = '(150,205,235,0)' if Set == 'Brushed' else '(235,170,90,0)'
    for wall in (False, True):
        name = f'{Set}{"Wall" if wall else "Floor"}Light'
        watts, radius = (10, 4) if wall else (5, 3)
        desc = ('A light strip down the face of a wall. Place it on the floor just below the wall. Together with floor strips it makes a ring of light across a hall.'
                if wall else 'A light strip set into the deck. Lay it in a line across a hall.')
        extra = f'''
    <altitudeLayer>BuildingOnTop</altitudeLayer>
    <placeWorkers>
      <li>Placeworker_AttachedToWall</li>
    </placeWorkers>
    <building>
      <isAttachment>true</isAttachment>
    </building>''' if wall else ''
        lights.append(f'''
  <ThingDef ParentName="SI_FloorPieceBase">
    <defName>SI_{name}</defName>
    <label>{word} {'wall' if wall else 'floor'} light strip</label>
    <description>{desc}</description>
    <thingClass>StarshipInteriors.Building_StripLight</thingClass>
    <drawerType>MapMeshAndRealTime</drawerType>
    <tickerType>Rare</tickerType>
    <uiOrder>{90 + 2*i + wall}</uiOrder>
    <rotatable>{str(not wall).lower()}</rotatable>
    <researchPrerequisites><li>Electricity</li></researchPrerequisites>
    <graphicData>
      <texPath>{T}/Lights/{name}_off</texPath>
      <graphicClass>{'Graphic_Single' if wall else 'Graphic_Multi'}</graphicClass>
      <shaderType>Transparent</shaderType>
      {'<drawOffset>(0,0,1)</drawOffset>' if wall else ''}
    </graphicData>
    <uiIconPath>{T}/Lights/{Set}{'Wall' if wall else 'Floor'}Light_on{'' if wall else '_north'}</uiIconPath>
    <costList><Steel>{10 if wall else 5}</Steel></costList>{extra}
    <comps>
      <li Class="CompProperties_Power">
        <compClass>CompPowerTrader</compClass>
        <basePowerConsumption>{watts}</basePowerConsumption>
      </li>
      <li Class="CompProperties_Flickable"/>
      <li Class="CompProperties_Glower">
        <glowRadius>{radius}</glowRadius>
        <glowColor>{glow}</glowColor>
      </li>
    </comps>
    <modExtensions>
      <li Class="StarshipInteriors.LightExtension">
        <litPath>{T}/Lights/{Set}{'Wall' if wall else 'Floor'}Light_on</litPath>
        <turns>{str(not wall).lower()}</turns>
      </li>
    </modExtensions>
  </ThingDef>''')

thresholds = []
for i, (Set, word, precedence) in enumerate(SETS):
    for j, (kind, desc) in enumerate((('grooved', 'A grooved metal strip'), ('tread', 'A metal strip with raised tread'))):
        base = f'{T}/Thresholds/{Set}/{kind}'
        thresholds.append(f'''
  <ThingDef ParentName="SI_FloorPieceBase">
    <defName>SI_{Set}_threshold_{kind}</defName>
    <label>{word} {kind} threshold</label>
    <description>{desc} that covers the joint between two floors. Rotate it to choose which edge of the tile it lies on. Pieces in a line join into one strip.</description>
    <thingClass>StarshipInteriors.Building_Threshold</thingClass>
    <uiOrder>{45 + 2*i + j}</uiOrder>
    <rotatable>true</rotatable>
    <graphicData>
      <texPath>{base}</texPath>
      <graphicClass>Graphic_Multi</graphicClass>
      <shaderType>Transparent</shaderType>
      <drawOffsetNorth>(0,0,0.5)</drawOffsetNorth>
      <drawOffsetEast>(0.5,0,0)</drawOffsetEast>
      <drawOffsetSouth>(0,0,-0.5)</drawOffsetSouth>
      <drawOffsetWest>(-0.5,0,0)</drawOffsetWest>
    </graphicData>
    <uiIconPath>{base}_east</uiIconPath>
    <costList><Steel>1</Steel></costList>
    <modExtensions>
      <li Class="StarshipInteriors.ThresholdExtension">
        <set>{Set}</set>
        <kind>{kind}</kind>
      </li>
    </modExtensions>
  </ThingDef>''')

for name, parts in (('Thresholds', thresholds), ('Floors', floors), ('Walls', walls), ('Pipes', pipes), ('Doors', doors), ('Decals', decals), ('Lights', lights)):
    write(name + '.xml', ''.join(parts))
print('defs written')
