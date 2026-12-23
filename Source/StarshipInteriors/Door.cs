using RimWorld;
using UnityEngine;
using Verse;

namespace StarshipInteriors
{
    // A sliding door drawn from 16 pictures running from shut to open.
    public class Building_StarDoor : Building_Door
    {
        private const int Frames = 16;

        protected override void DrawAt(Vector3 drawLoc, bool flip = false)
        {
            DoorPreDraw();
            bool upDown = Rotation == Rot4.East || Rotation == Rot4.West;
            int frame = Mathf.Clamp(Mathf.RoundToInt(OpenPct * (Frames - 1)), 0, Frames - 1);
            string path = "Things/Building/StarshipInteriors/Doors/" + def.defName.Substring(3) + (upDown ? "_side_" : "_front_") + frame;
            Vector2 size = upDown ? new Vector2(1f, def.size.x) : new Vector2(def.size.x, 1f);
            Vector3 pos = drawLoc;
            pos.y = AltitudeLayer.DoorMoveable.AltitudeFor();
            Graphics.DrawMesh(MeshPool.GridPlane(size), pos, Quaternion.identity, MaterialPool.MatFrom(path, ShaderDatabase.Transparent), 0);
            Comps_PostDraw();
        }
    }
}
