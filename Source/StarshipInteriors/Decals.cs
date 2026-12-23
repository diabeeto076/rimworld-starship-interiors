using System.Collections.Generic;
using System.Linq;
using RimWorld;
using UnityEngine;
using Verse;

namespace StarshipInteriors
{
    // One build button for a set's decals: left-click places the last picked one,
    // right-click lists them all. Built on the game's dropdown so copying a decal still works.
    public abstract class Designator_Decals : Designator_Dropdown
    {
        private static readonly string[] Keys =
        {
            "drain_round", "drain_square", "drain_slot", "vent_grate", "pipe_window", "access_hatch",
            "round_hatch", "floor_socket", "hazard_frame", "arrow", "deck_number"
        };

        private readonly string name;
        private Designator current;

        protected Designator_Decals(string set, string name, float order)
        {
            this.name = name;
            Order = order;
            foreach (string key in Keys)
            {
                Designator_Build build = new Designator_Build(DefDatabase<ThingDef>.GetNamed("SI_" + set + "_" + key));
                Add(build);
                if (current == null) current = build;
            }
        }

        public override string Label => name;

        public override string Desc => "Flush floor details. Right-click to pick one.\n\n" + current.LabelCap + "\n" + current.Desc;

        public override void ProcessInput(Event ev)
        {
            current.ProcessInput(ev);
        }

        public override IEnumerable<FloatMenuOption> RightClickFloatMenuOptions
        {
            get
            {
                foreach (Designator_Build build in Elements.OfType<Designator_Build>().Where(b => b.Visible))
                {
                    ThingDef def = (ThingDef)build.PlacingDef;
                    yield return new FloatMenuOption(def.LabelCap, () =>
                    {
                        current = build;
                        SetActiveDesignator(build);
                        build.ProcessInput(new Event());
                    }, def);
                }
            }
        }
    }

    public class Designator_BrushedDecals : Designator_Decals
    {
        public Designator_BrushedDecals() : base("Brushed", "Brushed steel decals", 50f)
        {
        }
    }

    public class Designator_IndustrialDecals : Designator_Decals
    {
        public Designator_IndustrialDecals() : base("Industrial", "Industrial decals", 51f)
        {
        }
    }

    // canGenerateDefaultDesignator is false in XML so decals get no buttons of their own. The game also
    // reads that flag as "only certain beliefs may build this", so switch it back once the menu exists.
    [StaticConstructorOnStartup]
    public static class BuildableFix
    {
        static BuildableFix()
        {
            foreach (ThingDef def in DefDatabase<ThingDef>.AllDefsListForReading)
            {
                if (def.designationCategory?.defName == "SI_Starship") def.canGenerateDefaultDesignator = true;
            }
        }
    }
}
