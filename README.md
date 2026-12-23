# Starship Interiors (RimWorld 1.7)

Make your base look like the inside of a spaceship, in two styles: clean brushed steel and worn industrial.

- Seamless deck floors
- Bulkhead walls
- Sliding doors, one and two tiles wide
- Pipe trenches, one tile wide or split over a two-wide floor
- Floor details: drains, grates, hatches, markings
- Light strips for floor and wall that ring a hallway with light

Everything is under Architect > Starship.

## Install
Put this folder in `RimWorld/Mods` and enable it in the mod list.

## Build
Needs the .NET 10 SDK:

    dotnet build Source/StarshipInteriors -c Release

The DLL is written to `1.7/Assemblies`.

## Scripts
    powershell -ExecutionPolicy Bypass -File scripts/build.ps1
    powershell -ExecutionPolicy Bypass -File scripts/publish.ps1 -DryRun

`publish.ps1` updates the Steam Workshop item with [SteamCMD](https://developer.valvesoftware.com/wiki/SteamCMD). A mod must be uploaded from the game once before it can be updated this way.
