# SPDX-License-Identifier: GPL-2.0-or-later
"""M64 upstream integration ledger: the M63 ledger (every field the M61 brief lists) with the M64 evidence applied.
Record ids keep their M61 names so the two ledgers compare record for record.

Writes reports/m64-prov/integration_ledger.json and X100T_UPSTREAM_INTEGRATION_LEDGER.md (both generated; edit this file).
Inventory statuses are read from the M64 inventory (reports/m64_tools/inventory.py); upstream facts are the read-only metadata saved in
reports/m61-prov/upstream/ (2026-12-05). Source availability and permission are separate fields.
"""
import json
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parents[2]
INVENTORY = ROOT / "reports/m64-prov/feature_inventory.generated.json"
OUT_JSON = ROOT / "reports/m64-prov/integration_ledger.json"
OUT_MD = ROOT / "X100T_UPSTREAM_INTEGRATION_LEDGER.md"

CLASSES = ("AUTHORIZED FOR INTEGRATION", "AUTHORIZED FOR LOCAL USE ONLY", "PUBLIC LICENSED SOURCE", "REFERENCE ONLY",
           "PERMISSION UNKNOWN", "INCOMPATIBLE", "BLOCKED", "ALREADY IMPLEMENTED")
APPROACHES = {"A": "direct integration of an authorized X100T implementation",
              "B": "adaptation of an authorized implementation from another camera",
              "C": "authorized supporting library with our native interface",
              "D": "independent implementation from established technical findings",
              "E": "retention of our existing implementation",
              "F": "deferred: compatibility, permission or technical blocker"}

FIELDS = ("id", "feature", "local_status", "upstream_developer", "repository", "source_revision", "relevant_files",
          "license", "permissions", "local_use_rights", "redistribution_rights", "dependencies", "cameras",
          "x100t_evidence", "upstream_defects", "native_ui", "persistent_settings", "recipe_compatibility",
          "runtime_memory", "capture_pipeline", "existing_tests", "required_tests", "approach", "approach_reason",
          "classification", "source_available_locally", "integration_status", "remaining_work")

# Upstream sources, as established on 2026-12-05 (X100T_M61_UPSTREAM_INTEGRATION.md §2).
X70VIEW_MAIN = dict(repository="the private upstream repository (private; no LICENSE)", license="none (private repository)",
                    permissions="Jake: local adaptation allowed (2026-11-05); no redistribution grant",
                    local_use_rights="yes (Jake's merged main only)", redistribution_rights="no")
PR2677 = dict(upstream_developer="itsties (Ties)", repository="a private upstream change (open, unmerged)",
              source_revision="head f1dceaff237b8c4b1ab631787dc0e658a99198e1", license="none (private repository)",
              permissions="none established; Ties' acknowledgment of our hue-stage report is not a source grant",
              local_use_rights="not established", redistribution_rights="no", source_available_locally=False)
FUJIMOD = dict(upstream_developer="justjake and contributors", repository="justjake/fujimod (public)",
               license="GPL-2.0", permissions="public license", local_use_rights="yes, under GPL-2.0",
               redistribution_rights="under GPL-2.0 terms only", source_available_locally=True)
TAYLOR = dict(upstream_developer="Taylor Chapman", repository="Taylor Chapman's effects source (adapted/taylor/)",
              license="none stated", permissions="local adaptation allowed (2026-11-05)",
              local_use_rights="yes", redistribution_rights="no")
OURS = dict(upstream_developer="none (ours)", repository="workspace .tools/x100t-dev", source_revision="records/m60-end",
            license="ours", permissions="ours", local_use_rights="yes", redistribution_rights="ours, firmware excluded",
            source_available_locally=True)
NONE_UPSTREAM = dict(upstream_developer="none known", repository="none", source_revision="none", relevant_files="none",
                     license="n/a", permissions="n/a", local_use_rights="n/a", redistribution_rights="n/a",
                     source_available_locally=False)

DEFAULTS = dict(dependencies="native menu framework (M46), settings format 3", cameras="X100T 1.11",
                x100t_evidence="see the inventory entry", upstream_defects="none known",
                native_ui="native rows and pickers", persistent_settings="settings format 3",
                recipe_compatibility="recipe schema version 1", runtime_memory="within the 327,680-byte mod region",
                capture_pipeline="still pass", existing_tests="approved regression (M64 final)",
                required_tests="unchanged regression", relevant_files="see the inventory entry")

KEYBOARD_BLOCK = ("no native keyboard host: the stock keyboard engine (0x107b2c4) runs only inside the wireless app "
                  "state machine (state word 0x15eec34); hosting it from a mod row is a foreign-state hook "
                  "(X100T_M61_NATIVE_KEYBOARD.md §4)")


def inventory():
    data = json.loads(INVENTORY.read_text(encoding="utf-8"))
    return {i + 1: f for i, f in enumerate(data["features"])}


def record(inv, number=None, name=None, **fields):
    entry = dict(DEFAULTS)
    if number is not None:
        item = inv[number]
        entry.update(id=f"INV-{number:02d}", feature=name or item["name"], local_status=item["status"],
                     relevant_files=item.get("implementation") or "none", x100t_evidence=item.get("m40_state") or "none",
                     upstream_defects="none known")
    else:
        entry.update(id=fields.pop("id"), feature=name, local_status="NOT IN INVENTORY")
    entry.update(fields)
    missing = [k for k in FIELDS if k not in entry]
    if missing:
        raise SystemExit(f"{entry['id']}: missing {missing}")
    if entry["classification"] not in CLASSES or entry["approach"] not in APPROACHES:
        raise SystemExit(f"{entry['id']}: bad classification or approach")
    return {k: entry[k] for k in FIELDS}


def retained(inv, number, **extra):
    """An inventory feature we built ourselves and keep (approach E)."""
    fields = dict(OURS, approach="E", approach_reason="our implementation is verified in the approved emulator; "
                  "no authorized upstream X100T implementation exists to compare", classification="ALREADY IMPLEMENTED",
                  integration_status="retained unchanged", remaining_work="physical verification (NO-GO)")
    fields.update(extra)
    return record(inv, number, **fields)


def deferred(inv, number, reason, **extra):
    fields = dict(NONE_UPSTREAM, approach="F", approach_reason=reason, classification="BLOCKED",
                  integration_status="not started", remaining_work=reason)
    fields.update(extra)
    return record(inv, number, **fields)


def build():
    inv = inventory()
    rows = []
    # Retained local implementations (verified or partial in the approved emulator).
    rows.append(retained(inv, 1, upstream_developer="ours; FujiMod/the private upstream repository film identities as local reference",
                         x100t_evidence="11 stock films swept; added films carried from X100VI (M52)",
                         upstream_defects="a private upstream change reports RAW CONVERSION films and 13 extraction routines (not compared)"))
    rows.append(retained(inv, 2))
    rows.append(retained(inv, 3, approach_reason="stock bracketing with our slots; multi-frame capture never completes "
                         "in the approved emulator (M59) and upstream (a private upstream change)",
                         remaining_work="multi-frame capture is blocked in both emulators"))
    rows.append(retained(inv, 4))
    rows.append(retained(inv, 5, x100t_evidence="M58 single-execution correction"))
    rows.append(retained(inv, 6))
    rows.append(retained(inv, 9, **{k: v for k, v in TAYLOR.items()}, source_revision="adapted/taylor/grain (M43)",
                         approach="E", approach_reason="authorized local adaptation already integrated (B in M43)"))
    rows.append(retained(inv, 10))
    rows.append(retained(inv, 11, **TAYLOR, source_revision="adapted/taylor/color_chrome (M44)"))
    rows.append(retained(inv, 13, **TAYLOR, source_revision="adapted/taylor/halation (M44)"))
    for n in (14, 15, 16, 21, 58, 59):
        rows.append(retained(inv, n))
    rows.append(retained(inv, 24, x100t_evidence="SAVE CURRENT SETTINGS, DUPLICATE, DELETE, favorites, C1-C7 (M50-M57); M64: UPDATE RECIPE "
                         "(file and name kept, verified backup and replace; X100T_M64_RECIPE_UPDATE.md)",
                         upstream_defects="a private upstream change reports recipe work for the X100T; source not available or authorized"))
    rows.append(retained(inv, 25))
    rows.append(retained(inv, 60))
    rows.append(retained(inv, 65))
    rows.append(retained(inv, 7, local_status="HOST ONLY"))
    rows.append(retained(inv, 29))

    # Group A: native text entry and recipe management.
    rows.append(record(inv, None, id="M61-A-01", name="Native stock keyboard (text entry)", **PR2677,
                       relevant_files="lib/text-entry/stock_keyboard.c, eight stock tables (as reported)",
                       dependencies="FujiMod a private upstream change for the Wi-Fi guide only; none for the keyboard itself (reported)",
                       cameras="X100T (reported)", x100t_evidence="ours: engine 0x107b2c4, fields 0x1c1/0xbe/0x1c3/"
                       "0x1c4/0x1ff/0x200, native NAME and EDIT FILE NAME routes driven (X100T_M61_NATIVE_KEYBOARD.md)",
                       upstream_defects="revisions 8c85ef9308 and d236c995f7 are absent locally",
                       native_ui="stock keyboard and glyphs", persistent_settings="none",
                       recipe_compatibility="names up to 63 characters in the schema; native fields 24/32/63 bytes",
                       runtime_memory="stock buffers 0xcbc568-0xcbc670; no mod memory measured",
                       capture_pipeline="none", existing_tests="none",
                       required_tests="open, insert, delete, cursor, SET, BACK, reentry, bounds",
                       approach="F", approach_reason="upstream permission unknown and source absent; our independent "
                       "path (D) is mapped but needs a host state for mod rows", classification="PERMISSION UNKNOWN",
                       integration_status="stock engine traced and driven through stock routes; M62 invocation contract: init 0x107c714 "
                       "and dispatch 0x107b2c4 take no arguments, read and store settings 0xb0/0xb1 only, and are "
                       "called only from the wireless/text app states 0xfe4000-0xfe9000 (X100T_M62_NATIVE_KEYBOARD.md); "
                       "not hostable without those settings",
                       remaining_work=KEYBOARD_BLOCK))
    rows.append(record(inv, None, id="M61-A-02", name="RENAME RECIPE", **OURS, relevant_files="mod/x100t_fx_recipes.c",
                       dependencies="native keyboard host (M61-A-01)",
                       x100t_evidence="the library reads 'name' (limit 63); writes go through the verified save route",
                       native_ui="would sit under recipe actions", persistent_settings="none (recipe file metadata)",
                       recipe_compatibility="name field only; RECnnnnn.JSN unchanged", runtime_memory="not measured",
                       capture_pipeline="none", existing_tests="none",
                       required_tests="X100T_M61_RECIPE_NAMING.md §4 matrix", approach="F",
                       approach_reason="blocked on the keyboard host; no control exposed",
                       classification="BLOCKED", integration_status="designed, not implemented",
                       remaining_work="keyboard host, then the rename transaction"))
    rows.append(record(inv, None, id="M61-A-03", name="Naming during SAVE CURRENT SETTINGS", **OURS,
                       relevant_files="mod/x100t_fx_recipes.c (save route)", dependencies="M61-A-01",
                       x100t_evidence="saves now name new recipes automatically", native_ui="stock keyboard after SAVE",
                       persistent_settings="none", recipe_compatibility="unchanged", runtime_memory="not measured",
                       capture_pipeline="none", existing_tests="M57 save tests",
                       required_tests="cancel creates no file; 32/255 limits", approach="F",
                       approach_reason="blocked on the keyboard host", classification="BLOCKED",
                       integration_status="designed, not implemented", remaining_work="keyboard host"))
    rows.append(record(inv, None, id="M61-A-04", name="C1-C7 custom setting names", **PR2677,
                       relevant_files="not available", dependencies="M61-A-01; stock custom-slot records",
                       x100t_evidence="C1-C7 native (M50-M57)", native_ui="stock EDIT/SAVE CUSTOM SETTING",
                       persistent_settings="name storage undecided (X100T_M61_CUSTOM_SETTING_NAMES.md)",
                       recipe_compatibility="favorites name recipes; slot names would differ",
                       runtime_memory="not measured", capture_pipeline="none", existing_tests="C1-C7 tests",
                       required_tests="seven slots, recall, cold boot, reset", approach="F",
                       approach_reason="upstream permission unknown; our path blocked on the keyboard host",
                       classification="PERMISSION UNKNOWN", integration_status="not started",
                       remaining_work="keyboard host; choose name storage"))
    rows.append(record(inv, 27, name="Recipe editing, update from current, AUTO-UPDATE CURRENT", **X70VIEW_MAIN,
                       upstream_developer="justjake", source_revision="the private upstream repository main <private rev> (X70)",
                       dependencies="recipe serializer; explicit confirmation", cameras="X70",
                       native_ui="X70 flows not reviewed for X100T", persistent_settings="recipe files",
                       recipe_compatibility="schema version 1", runtime_memory="not measured", capture_pipeline="none",
                       existing_tests="none here", required_tests="identity, favorites, confirmation, cancel",
                       approach="F", approach_reason="naming first, as the brief orders; no update control added",
                       classification="AUTHORIZED FOR LOCAL USE ONLY", source_available_locally=True,
                       integration_status="not started", remaining_work="after naming"))
    rows.append(record(inv, 26, name="Recipe author metadata", **OURS, approach="E",
                       approach_reason="host editor already carries author (limit 127)",
                       classification="ALREADY IMPLEMENTED", integration_status="host only",
                       remaining_work="camera display needs the keyboard only to edit"))
    for cid, name in (("M61-A-05", "Recipe comparison"), ("M61-A-06", "UNSELECT"), ("M61-A-07", "SETTING CONTROL")):
        rows.append(record(inv, None, id=cid, name=name, **X70VIEW_MAIN, upstream_developer="justjake",
                           source_revision="not located for the X100T", source_available_locally=False,
                           approach="F", approach_reason="not reviewed in M61; group A primaries first",
                           classification="REFERENCE ONLY", integration_status="not started",
                           remaining_work="locate and assess"))

    # Group B: photographic pipeline.
    rows.append(record(inv, 23, name="Added films in RAW CONVERSION", **PR2677,
                       x100t_evidence="M62: stock RAW CONVERSION driven natively in experimental build 4 (run "
                       "m62-j: Velvia picked, new DSCF0002.JPG FilmMode 0x200 against 0x0, RAF kept); the approved "
                       "emulator refuses the screen (NativeError: JPEG marker prefix is invalid, run m62-r-explore)",
                       relevant_files="films/raw-conversion; picker step +0x11a (reported)",
                       upstream_defects="revisions 01fc8f35c5, 2cdfef9a01, 0357de8249 absent locally",
                       approach="F", approach_reason="upstream permission unknown; our mod cannot be loaded in the only "
                       "emulator that reaches the screen", classification="PERMISSION UNKNOWN",
                       integration_status="stock behavior verified (experimental); M63: with the mod loaded the RAW CONVERSION picker "
                       "still lists only the 11 stock films; its film list is not one of the patched nodes or slots",
                       remaining_work="M64: no stored 11-film list exists outside the six menu children tables the "
                       "mod already extends, so the picker builds its rows at run time; trace it in the experimental "
                       "emulator with a RAM search step (X100T_M64_RAW_CONVERSION.md)"))
    rows.append(record(inv, None, id="M61-B-01", name="WB SHIFT on newer films", **PR2677,
                       relevant_files="reported fb4c915358", approach="F",
                       approach_reason="M63: shooting WB SHIFT responds with CLASSIC NEG (experimental, neutrals only; "
                       "X100T_M63_WB_SHIFT.md); RAW CONVERSION part depends on INV-23", classification="PERMISSION UNKNOWN",
                       integration_status="M64: shooting WB SHIFT verified on the approved emulator for PROVIA, "
                       "ASTIA, CLASSIC CHROME, ETERNA, CLASSIC NEG., ETERNA BLEACH BYPASS, NOSTALGIC NEG., REALA ACE, a card "
                       "film and ACROS on a color scene; no code needed and none taken from upstream (X100T_M64_WB_SHIFT.md)",
                       remaining_work="RAW CONVERSION part (INV-23); upstream source permission"))
    rows.append(record(inv, 12, **TAYLOR, source_revision="tone_fx.c (the private upstream repository origin/main <private rev>, blob b3b20be3), "
                       "MONOCHROMATIC COLOR stage only", source_available_locally=True,
                       relevant_files="mod/x100t_mono_color.c; tests/test_m64_mono_color.py",
                       x100t_evidence="M64: host word-exact against upstream for all 361 settings; toned ACROS, "
                       "MONOCHROME and its filters with decoded Y identical (M62 static register table recorded)",
                       approach="B", approach_reason="M64: Taylor Chapman's merged tone effects adapted locally under "
                       "the local adaptation permission (X100T_ADAPTATION_LEDGER.md); a private upstream change (Ties) not used",
                       classification="AUTHORIZED FOR LOCAL USE ONLY",
                       integration_status="M64: native page, settings, recipes, C1-C7; 95 of 95 emulator checks "
                       "(X100T_M64_MONOCHROMATIC_COLOR.md)",
                       remaining_work="physical verification (NO-GO); graying the row for color films"))
    rows.append(deferred(inv, 57, "stock GRAIN TEXTURE does not exist on the X100T; our grain (Taylor's) already "
                         "exposes STRENGTH and SIZE; M63: the manual lists TEXTURE without options or definition, so it is not "
                         "implemented (X100T_M63_GRAIN_TEXTURE.md)"))
    rows.append(deferred(inv, 17, "not reached in M61", classification="BLOCKED"))
    rows.append(deferred(inv, 18, "not reached in M61"))
    rows.append(deferred(inv, 20, "settings offsets +0x48c reported, not verified; a private upstream change deferred",
                         **{k: v for k, v in dict(upstream_developer="tho160", repository="a private upstream change "
                            "(draft, blocked)", source_revision="head f51748e1 (absent locally)").items()},
                         classification="PERMISSION UNKNOWN"))
    rows.append(deferred(inv, 8, "not reached in M61"))

    # Group C: shooting and display.
    rows.append(deferred(inv, 34, "experimental stock menus driven natively (P12, M62); M63: the mod loads there and its "
                         "native menus draw; M64: stock GRID 9, GRID 24 and HD FRAMING selected and stored natively there, "
                         "overlay not observed; golden ratio not implemented (X100T_M64_FRAMING.md)"))
    rows.append(deferred(inv, 32, "a private upstream change draft and blocked; offsets reported, not verified",
                         upstream_developer="tho160", repository="a private upstream change",
                         source_revision="head f51748e1 (absent locally)", classification="PERMISSION UNKNOWN"))
    rows.append(deferred(inv, 33, "not reached; depends on aspect ratios"))
    rows.append(deferred(inv, 39, "no ND hardware path in the emulator"))
    rows.append(record(inv, None, id="M61-C-01", name="View mode / eye sensor", **FUJIMOD,
                       source_revision="a private upstream change head 6edd4a29 (open)", relevant_files="I2C status-frame target",
                       cameras="X30 (target 0x44)", approach="F", approach_reason="not in our emulator base; X30 only",
                       classification="PUBLIC LICENSED SOURCE", integration_status="not started",
                       remaining_work="X100T eye-sensor evidence"))
    rows.append(deferred(inv, 37, "focus is not modeled (M59)"))

    # Group D: capture and connectivity.
    rows.append(deferred(inv, 48, "movie not exercised (M59)"))
    rows.append(deferred(inv, 49, "HDMI not modeled"))
    rows.append(deferred(inv, 51, "storage backup not reached"))
    rows.append(record(inv, None, id="M61-D-01", name="Smartphone wireless / PC AUTO SAVE", **FUJIMOD,
                       source_revision="a private upstream change head fe3c1d29 (open)", relevant_files="virtual MT5931 access point",
                       cameras="X70 (integration test)", approach="F",
                       approach_reason="approved emulator refuses Wi-Fi MMIO 0xfff5102e (run m61-k-pcautosave)",
                       classification="PUBLIC LICENSED SOURCE", integration_status="not started",
                       remaining_work="X100T Wi-Fi model"))
    rows.append(record(inv, None, id="M61-D-02", name="X100T emulator startup (FujiMod a private upstream change)", **FUJIMOD,
                       source_revision="landed as 40513590faf026863880a4224d8851d5e29c103c (ancestor of main "
                       "b317664a, 47 commits behind)", relevant_files="catalog x100t/1.11, emulator crates",
                       cameras="X100T", x100t_evidence="our M60 P1-P11 reach REC independently",
                       upstream_defects="the catalog's X100T entry lacks cfgdata_location (M62 P12: pointer 0xBE0748); "
                       "M61's 'legitimate base 0' claim was a hex error (0xBE0548)",
                       approach="F", approach_reason="approved emulator is not replaced automatically; "
                       "experimental only", classification="PUBLIC LICENSED SOURCE",
                       integration_status="reference; P12 applied in experimental build 4: MENU/OK, DISP/BACK, selector, "
                       "Q, shutter, dial, playback and power work",
                       remaining_work="M63: emulator-only mod loader works (X100T_M63_EXPERIMENTAL_LOADER.md); full "
                       "qualification matrix remains"))
    rows.append(record(inv, None, id="M61-D-03", name="X100T golden rows for added films (a private upstream change)", **PR2677,
                       approach="F", approach_reason="draft; permission unknown", classification="PERMISSION UNKNOWN",
                       integration_status="not started", remaining_work="permission",
                       ) | {"repository": "a private upstream change (draft)", "source_revision": "head 9b3266bc"})
    rows.append(record(inv, None, id="M61-D-04", name="X100F XPan mod", **FUJIMOD,
                       source_revision="x100f-xpan-mod (GPL-2.0)", cameras="X100F", approach="F",
                       approach_reason="other body, other firmware", classification="REFERENCE ONLY",
                       integration_status="not started", remaining_work="none planned"))
    covered = {int(r["id"][4:]) for r in rows if r["id"].startswith("INV-")}
    for n in sorted(set(inv) - covered):
        blocked = inv[n]["status"] == "BLOCKED"
        rows.append(deferred(inv, n, "outside M61 scope; " + ("blocked as recorded in the inventory" if blocked else
                             "only the FujiMod manual's description is known"),
                             repository="none" if blocked else "fujimod.com manual (description only)",
                             classification="BLOCKED" if blocked else "REFERENCE ONLY"))
    rows.sort(key=lambda r: (not r["id"].startswith("INV-"), r["id"]))
    ids = [r["id"] for r in rows]
    if len({r["id"] for r in rows if r["id"].startswith("INV-")}) != len(inv):
        raise SystemExit("inventory not fully covered")
    if len(ids) != len(set(ids)):
        raise SystemExit("duplicate ledger ids")
    return rows


def markdown(rows):
    out = ["# X100T upstream integration ledger (M64)", "",
           "*Generated by `reports/m64_tools/integration_ledger.py`; the machine-readable form is "
           "`reports/m64-prov/integration_ledger.json`. Credits: Jake Teton-Landis, itsties (Ties), andywot (HTCake), "
           "Christopher Rudmin (Christopherru), Taylor Chapman, MariMul, frogboy33b, Bryce Joles, tho160.*", "",
           "Source availability and permission are separate columns. Access to a private repository is not permission "
           "to copy it, and an acknowledgment of our research is not a source grant.", "",
           "## Approaches", ""]
    out += [f"- **{k}**: {v}" for k, v in APPROACHES.items()]
    counts = {}
    for r in rows:
        counts[r["classification"]] = counts.get(r["classification"], 0) + 1
    out += ["", "## Classification counts", ""] + [f"- {k}: {counts.get(k, 0)}" for k in CLASSES]
    out += ["", "## Summary", "", "| Id | Feature | Local status | Upstream | Available here | Classification | "
            "Approach | Status |", "|---|---|---|---|---|---|---|---|"]
    for r in rows:
        out.append(f"| {r['id']} | {r['feature']} | {r['local_status']} | {r['repository']} | "
                   f"{'yes' if r['source_available_locally'] else 'no'} | {r['classification']} | {r['approach']} | "
                   f"{r['integration_status']} |")
    out += ["", "## Records", ""]
    for r in rows:
        out.append(f"### {r['id']}: {r['feature']}")
        out.append("")
        out += [f"- {k}: {r[k]}" for k in FIELDS if k not in ("id", "feature")]
        out.append("")
    out.append("NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.")
    return "\n".join(out) + "\n"


def main():
    rows = build()
    OUT_JSON.write_text(json.dumps({"schema": 1, "milestone": "M64", "date": "2026-12-06", "fields": FIELDS,
                                    "classifications": CLASSES, "approaches": APPROACHES, "records": rows},
                                   indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    OUT_MD.write_text(markdown(rows), encoding="utf-8")
    print(len(rows), "records")
    return 0


if __name__ == "__main__":
    sys.exit(main())
