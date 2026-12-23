using System.Collections.Generic;
using RimWorld;
using UnityEngine;
using Verse;

namespace StarshipInteriors
{
    public class CompProperties_Marking : CompProperties
    {
        public string set;      // "Brushed" or "Industrial"

        public CompProperties_Marking()
        {
            compClass = typeof(CompMarking);
        }
    }

    // Lettering painted between the two bars of a deck marking. The player chooses it.
    public class CompMarking : ThingComp, IRenameable
    {
        public const int MaxLength = 5;
        public const string Characters = "ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789-./!?# ";
        private const string Default = "03";

        private string text = Default;

        public string RenamableLabel
        {
            get => text;
            set
            {
                text = (value ?? "").ToUpperInvariant();
                if (parent.Spawned) parent.Map.mapDrawer.MapMeshDirty(parent.Position, MapMeshFlagDefOf.Things);
            }
        }

        public string BaseLabel => Default;

        public string InspectLabel => text;

        public override void PostExposeData()
        {
            base.PostExposeData();
            Scribe_Values.Look(ref text, "markingText", Default);
        }

        public override string CompInspectStringExtra()
        {
            return "Marking: " + text;
        }

        public override IEnumerable<Gizmo> CompGetGizmosExtra()
        {
            yield return new Command_Action
            {
                defaultLabel = "Rename",
                defaultDesc = "Choose what is painted here: up to " + MaxLength + " letters, digits, spaces or - . / ! ? #",
                icon = TexButton.Rename,
                action = () => Find.WindowStack.Add(new Dialog_RenameMarking(this))
            };
        }

        public override void PostPrintOnto(SectionLayer layer)
        {
            if (text.Length == 0) return;
            string set = ((CompProperties_Marking)props).set;
            // Measured in font dots: each character is 5 wide with a gap of 1.
            float units = 6 * text.Length - 1;
            float dot = Mathf.Min(6f, 76f / units) / 96f;       // long text shrinks to stay between the bars
            Vector3 along = parent.Rotation.RighthandCell.ToVector3();
            for (int i = 0; i < text.Length; i++)
            {
                if (text[i] == ' ') continue;
                Material mat = MaterialPool.MatFrom("Things/Building/StarshipInteriors/Markings/" + set + "/g_" + (int)text[i], ShaderDatabase.Transparent);
                Vector3 centre = parent.TrueCenter() + along * ((6 * i + 2.5f - units / 2f) * dot);
                centre.y += 0.01f;
                // The picture is a square 8 dots across with the character in its middle.
                Printer_Plane.PrintPlane(layer, centre, new Vector2(8 * dot, 8 * dot), mat, parent.Rotation.AsAngle);
            }
        }
    }

    public class Dialog_RenameMarking : Dialog_Rename<CompMarking>
    {
        public Dialog_RenameMarking(CompMarking marking) : base(marking)
        {
        }

        // The text field keeps names shorter than this.
        protected override int MaxNameLength => CompMarking.MaxLength + 1;

        protected override AcceptanceReport NameIsValid(string name)
        {
            foreach (char c in name.ToUpperInvariant())
            {
                if (CompMarking.Characters.IndexOf(c) < 0) return "'" + c + "' cannot be painted.";
            }
            return name.Trim().Length != 0;
        }
    }
}
