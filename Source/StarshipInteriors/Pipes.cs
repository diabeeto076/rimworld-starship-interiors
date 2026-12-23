using RimWorld;
using UnityEngine;
using Verse;

namespace StarshipInteriors
{
    // Which pictures a pipe uses.
    public class PipeExtension : DefModExtension
    {
        public string set;      // "Brushed" or "Industrial"
        public bool wide;       // half tiles that pair up into a run down a two-wide floor
    }

    // A floor pipe that picks its picture from the pipes around it.
    public class Building_Pipe : Building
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

        // The wide pieces look two cells away, so redraw that far.
        private static void Refresh(Map map, IntVec3 centre)
        {
            foreach (IntVec3 c in CellRect.CenteredOn(centre, 2))
            {
                if (c.InBounds(map)) map.mapDrawer.MapMeshDirty(c, MapMeshFlagDefOf.Things);
            }
        }

        private bool Has(int dx, int dz)
        {
            IntVec3 c = Position + new IntVec3(dx, 0, dz);
            if (!c.InBounds(Map)) return false;
            var things = c.GetThingList(Map);
            for (int i = 0; i < things.Count; i++)
            {
                if (things[i].def == def) return true;
            }
            return false;
        }

        private string Narrow()
        {
            string name = (Has(0, 1) ? "N" : "") + (Has(1, 0) ? "E" : "") + (Has(0, -1) ? "S" : "") + (Has(-1, 0) ? "W" : "");
            return name.Length == 0 ? "single" : name;
        }

        // Half pieces are named for the edge or corner of the tile the pipe lies against.
        private string Wide()
        {
            bool n = Has(0, 1), e = Has(1, 0), s = Has(0, -1), w = Has(-1, 0);
            int count = (n ? 1 : 0) + (e ? 1 : 0) + (s ? 1 : 0) + (w ? 1 : 0);
            if (count == 3)
            {
                return "half_" + (!n ? "S" : !s ? "N" : !e ? "W" : "E");
            }
            if (count == 2 && (n != s) && (e != w))
            {
                string a = e ? "E" : "W", b = n ? "N" : "S";
                string notA = e ? "W" : "E", notB = n ? "S" : "N";
                bool runsAcross = Has(e ? 2 : -2, 0), runsUp = Has(0, n ? 2 : -2);
                if (runsAcross && runsUp) return "half_corner_outer_" + b + a;
                if (runsUp) return "half_end_" + a + "_" + notB;
                return "half_end_" + b + "_" + notA;
            }
            if (count == 4)
            {
                // The one missing diagonal marks the inside of a turn.
                bool ne = Has(1, 1), nw = Has(-1, 1), se = Has(1, -1), sw = Has(-1, -1);
                if ((ne ? 1 : 0) + (nw ? 1 : 0) + (se ? 1 : 0) + (sw ? 1 : 0) == 3)
                {
                    return "half_corner_inner_" + (!ne ? "SW" : !nw ? "SE" : !se ? "NW" : "NE");
                }
            }
            return Narrow();
        }

        public override void Print(SectionLayer layer)
        {
            PipeExtension ext = def.GetModExtension<PipeExtension>();
            string name = ext.wide ? Wide() : Narrow();
            Material mat = MaterialPool.MatFrom("Things/Building/StarshipInteriors/Pipes/" + ext.set + "/pipe_" + name, ShaderDatabase.Transparent);
            Printer_Plane.PrintPlane(layer, this.TrueCenter(), Vector2.one, mat);
        }
    }
}
