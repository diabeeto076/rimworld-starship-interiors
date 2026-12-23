using RimWorld;
using UnityEngine;
using Verse;

namespace StarshipInteriors
{
    public class LightExtension : DefModExtension
    {
        public string litPath;
        public bool turns;      // has a picture per direction
    }

    // The dark strip is part of the map; the lit glass is drawn over it while the light is on.
    public class Building_StripLight : Building
    {
        protected override void DrawAt(Vector3 drawLoc, bool flip = false)
        {
            CompGlower glower = GetComp<CompGlower>();
            if (glower != null && glower.Glows)
            {
                LightExtension ext = def.GetModExtension<LightExtension>();
                string path = ext.turns ? ext.litPath + "_" + (Rotation.IsHorizontal ? "east" : "north") : ext.litPath;
                Vector3 pos = drawLoc + def.graphicData.drawOffset;
                pos.y = def.Altitude + 0.02f;
                Graphics.DrawMesh(MeshPool.plane10, pos, Quaternion.identity, MaterialPool.MatFrom(path, ShaderDatabase.Transparent), 0);
            }
            Comps_PostDraw();
        }
    }
}
