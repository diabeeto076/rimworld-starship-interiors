using RimWorld;
using UnityEngine;
using Verse;

namespace StarshipInteriors
{
    public class ThresholdExtension : DefModExtension
    {
        public string set;      // "Brushed" or "Industrial"
        public string kind;     // "grooved" or "tread"
    }

    // A strip lying over the edge of its tile that the piece faces, to hide where two floors meet.
    // Pieces in line with each other join into one strip.
    public class Building_Threshold : Building
    {
        public override void SpawnSetup(Map map, bool respawningAfterLoad)
        {
            base.SpawnSetup(map, respawningAfterLoad);
            Refresh(map, Position);
        }

        public override void DeSpawn(DestroyMode mode = DestroyMode.Vanish)
        {
            Map map = Map;
            IntVec3 cell = Position;
            base.DeSpawn(mode);
            Refresh(map, cell);
        }

        private static void Refresh(Map map, IntVec3 centre)
        {
            foreach (IntVec3 c in CellRect.CenteredOn(centre, 2))
            {
                if (c.InBounds(map)) map.mapDrawer.MapMeshDirty(c, MapMeshFlagDefOf.Things);
            }
        }

        private bool Horizontal => Rotation == Rot4.North || Rotation == Rot4.South;

        private bool Faces(IntVec3 c, Rot4 rot)
        {
            if (!c.InBounds(Map)) return false;
            var things = c.GetThingList(Map);
            for (int i = 0; i < things.Count; i++)
            {
                if (things[i].def == def && things[i].Rotation == rot) return true;
            }
            return false;
        }

        // Is there a piece `step` tiles along the same line? It may have been placed from either side of it.
        private bool Continues(int step)
        {
            if (Horizontal)
            {
                int line = Position.z + (Rotation == Rot4.North ? 1 : 0);
                int x = Position.x + step;
                return Faces(new IntVec3(x, 0, line - 1), Rot4.North) || Faces(new IntVec3(x, 0, line), Rot4.South);
            }
            int column = Position.x + (Rotation == Rot4.East ? 1 : 0);
            int z = Position.z + step;
            return Faces(new IntVec3(column - 1, 0, z), Rot4.East) || Faces(new IntVec3(column, 0, z), Rot4.West);
        }

        public override void Print(SectionLayer layer)
        {
            ThresholdExtension ext = def.GetModExtension<ThresholdExtension>();
            // The pictures start at the west end, or at the north end.
            bool startOpen = !Continues(Horizontal ? -1 : 1);
            bool endOpen = !Continues(Horizontal ? 1 : -1);
            string end = startOpen && endOpen ? "single" : startOpen ? "start" : endOpen ? "end" : "mid";
            Material mat = MaterialPool.MatFrom("Things/Building/StarshipInteriors/Thresholds/" + ext.set + "/thr_" + ext.kind + "_" + (Horizontal ? "H" : "V") + "_" + end, ShaderDatabase.Transparent);
            IntVec3 facing = Rotation.FacingCell;
            Printer_Plane.PrintPlane(layer, this.TrueCenter() + new Vector3(facing.x * 0.5f, 0f, facing.z * 0.5f), Vector2.one, mat);
        }
    }
}
