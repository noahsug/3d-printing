#!/usr/bin/env python3
"""Collect read-only evidence from a Bambu Studio project. Output JSON to stdout."""
import argparse
import hashlib
import json
import re
import sys
from pathlib import Path
from xml.etree import ElementTree as ET
from zipfile import BadZipFile, ZipFile


PROFILES = Path("/Applications/BambuStudio.app/Contents/Resources/profiles/BBL")
# These settings can be compared directly in the project and plate G-code.
CHECK_SETTINGS = (
    "printer_settings_id", "print_settings_id", "curr_bed_type", "nozzle_diameter",
    "layer_height", "initial_layer_speed", "initial_layer_infill_speed",
    "wall_generator", "wall_loops", "filament_colour",
)
GCODE_TEMPLATES = (
    "machine_start_gcode", "change_filament_gcode", "machine_end_gcode",
    "time_lapse_gcode", "layer_change_gcode",
)
FILAMENT_SETTINGS = (
    "nozzle_temperature_initial_layer", "nozzle_temperature", "filament_max_volumetric_speed",
    "textured_plate_temp_initial_layer", "textured_plate_temp", "hot_plate_temp_initial_layer",
    "hot_plate_temp", "supertack_plate_temp_initial_layer", "supertack_plate_temp",
)
MODEL_FEATURES = {
    b"Outer wall", b"Inner wall", b"Overhang wall", b"Sparse infill",
    b"Internal solid infill", b"Top surface", b"Bottom surface",
    b"Bridge", b"Gap infill", b"Floating vertical shell",
}
FILAMENT_SELECT = re.compile(rb"^M620\s+S(\d+)A\b")


def metadata(node):
    return {v.get("key"): v.get("value") for v in node.findall("metadata")}


def profile_values(folder, name):
    """Resolve Studio's inheritance and included G-code templates from its local bundle."""
    cache = {}

    def read(key, visiting):
        if key in visiting:
            raise ValueError(f"Profile inheritance cycle at {key}")
        if key not in cache:
            file = folder / (key + ".json")
            if file.parent != folder or not file.is_file():
                raise ValueError(f"Installed profile unavailable: {key}")
            raw = json.loads(file.read_bytes())
            chain = ([raw["inherits"]] if raw.get("inherits") else []) + raw.get("include", [])
            effective = {}
            for parent in chain:
                effective.update(read(parent, visiting | {key}))
            effective.update(raw)
            cache[key] = effective
        return cache[key]

    return read(name, set())


def stock_comparison(settings, profiles):
    result = {}
    for kind, id_key, keys in (
        ("machine", "printer_settings_id", GCODE_TEMPLATES),
        ("process", "print_settings_id", ("initial_layer_speed", "initial_layer_infill_speed",
                                         "overhang_2_4_speed", "overhang_3_4_speed",
                                         "overhang_4_4_speed", "travel_speed")),
    ):
        try:
            stock = profile_values(profiles / kind, settings[id_key])
        except (KeyError, OSError, ValueError) as exc:
            result[kind] = {"comparison_unavailable": str(exc)}
            continue
        changes = {}
        for key in keys:
            if key in stock and settings.get(key) != stock[key]:
                changes[key] = ({"matches_installed_template": False} if key in GCODE_TEMPLATES
                                else {"project": settings.get(key), "installed": stock[key]})
        result[kind] = {"compared": [k for k in keys if k in stock], "differences": changes}
    result["filaments"] = []
    for slot, name in enumerate(settings.get("filament_settings_id", [])):
        entry = {"logical_filament": slot + 1, "preset": name}
        result["filaments"].append(entry)
        try:
            stock = profile_values(profiles / "filament", name)
        except (OSError, ValueError) as exc:
            entry["comparison_unavailable"] = str(exc)
            continue
        entry["compared"] = []
        entry["differences"] = {}
        for key in FILAMENT_SETTINGS:
            current, reference = settings.get(key), stock.get(key)
            if isinstance(current, list) and slot < len(current) and isinstance(reference, list) and len(reference) == 1:
                entry["compared"].append(key)
                if current[slot] != reference[0]:
                    entry["differences"][key] = {"project": current[slot], "installed": reference[0]}
    return result


def read_gcode(stream):
    digest = hashlib.md5()
    selected_tools = []
    layers = 0
    headers, config = {}, {}
    in_config = False
    active_object = None
    feature = b""
    relative_extrusion = False
    printed_ids = set()
    for raw in stream:
        digest.update(raw)
        line = raw.strip()
        if line.startswith(b"; CONFIG_BLOCK_"):
            in_config = line.endswith(b"START")
        elif in_config and line.startswith(b"; "):
            key, sep, value = line[2:].partition(b" = ")
            if sep and key.decode("utf-8", "replace") in CHECK_SETTINGS:
                config[key.decode()] = value.decode("utf-8", "replace")
        elif line.startswith((b"; total layer number:", b"; total filament length [mm]",
                              b"; total filament weight [g]", b"; model printing time:")):
            key, value = line[2:].decode().split(":", 1)
            headers[key.strip()] = value.strip()
        elif line in (b"; CHANGE_LAYER", b";LAYER_CHANGE"):
            layers += 1
        elif line.startswith((b"; OBJECT_ID:", b"; start printing object, unique label id:")):
            active_object = line.rsplit(b":", 1)[1].strip().decode("ascii", "replace")
        elif line.startswith(b"; stop printing object"):
            active_object = None
        elif line.startswith(b"; FEATURE:"):
            feature = line[10:].strip()
        elif line.startswith((b"M82", b"M83")) and line.partition(b";")[0].rstrip() in (b"M82", b"M83"):
            relative_extrusion = line.startswith(b"M83")
        elif (relative_extrusion and active_object and active_object not in printed_ids
              and feature in MODEL_FEATURES
              and line.startswith((b"G1 ", b"G2 ", b"G3 "))):
            move = line.partition(b";")[0]
            amount = re.search(rb"\bE([-+]?(?:\d+\.?\d*|\.\d+))", move)
            if amount and float(amount[1]) > 0 and re.search(rb"\b[XY][-+.\d]", move):
                printed_ids.add(active_object)
        elif line.startswith(b"M620"):
            select = FILAMENT_SELECT.match(line)
            if select:
                tool = int(select[1])
                if tool < 254 and (not selected_tools or tool != selected_tools[-1]):
                    selected_tools.append(tool)
    return {
        "gcode_header": headers, "gcode_config": config, "observed_layer_markers": layers,
        "ams_selection_sequence": selected_tools, "digest": digest.hexdigest(),
        "object_ids_with_verified_deposition": sorted(printed_ids),
    }


def rect_from_zone(points):
    # Check only an axis-aligned rectangular zone. The fallback is a manual preview.
    corners = {tuple(map(float, p.split("x"))) for p in points}
    xs, ys = sorted({p[0] for p in corners}), sorted({p[1] for p in corners})
    if len(corners) == 4 and len(xs) == len(ys) == 2:
        return [xs[0], ys[0], xs[1], ys[1]]


def overlaps(a, b):
    return a[0] < b[2] and b[0] < a[2] and a[1] < b[3] and b[1] < a[3]


def inspect_plate(archive, index, project_plate, sliced_plate, settings, object_names):
    paths = set(archive.namelist())
    meta = metadata(project_plate)
    gcode = meta.get("gcode_file") or f"Metadata/plate_{index}.gcode"
    gcode = gcode.lstrip("/")
    data = metadata(sliced_plate)
    issues, review = [], []
    plate = {"index": index, "name": meta.get("plater_name"), "issues": issues, "review": review}
    planned = [metadata(instance) for instance in project_plate.findall("model_instance")]
    plate["planned_instances"] = [dict(item, name=object_names.get(item.get("object_id"))) for item in planned]
    plate["objects"] = [obj.attrib for obj in sliced_plate.findall("object")]
    plate["filaments"] = [f.attrib for f in sliced_plate.findall("filament")]
    plate["warnings"] = [w.attrib for w in sliced_plate.findall("warning")]
    plate["slice"] = {k: data[k] for k in ("prediction", "outside", "support_used", "pause_count")
                      if k in data}
    if data.get("outside") == "true":
        issues.append("Slicer flags a part outside the build area")
    for obj in plate["objects"]:
        if obj.get("skipped") == "true":
            review.append(f"Confirm intentional skip of {obj.get('name')}")
    if gcode not in paths:
        plate["status"] = "unsliced_or_missing_toolpath"
        return plate
    planned_ids = {item["identify_id"] for item in planned if "identify_id" in item}
    sliced_ids = {obj["identify_id"] for obj in plate["objects"] if "identify_id" in obj}
    if planned_ids and sliced_ids and planned_ids != sliced_ids:
        review.append("Reconcile layout instance IDs with the stored slice object inventory")
    with archive.open(gcode) as stream:
        evidence = read_gcode(stream)
    config = evidence.pop("gcode_config")
    digest = evidence.pop("digest")
    plate.update(evidence, status="sliced")
    printed = plate["object_ids_with_verified_deposition"]
    headers = plate["gcode_header"]
    layers = plate["observed_layer_markers"]
    for obj in plate["objects"]:
        ident = obj.get("identify_id")
        if obj.get("skipped") != "true" and ident not in printed:
            review.append(f"Verify extrusion for {obj.get('name')}; recognized relative-extrusion model paths were not found")
    checksum = gcode + ".md5"
    if checksum in paths:
        plate["checksum_matches"] = archive.read(checksum).decode().strip().lower() == digest
        if not plate["checksum_matches"]:
            issues.append("G-code checksum mismatch")
    else:
        review.append("Package has no stored G-code checksum")
    if not layers or ("total layer number" in headers and int(headers["total layer number"]) != layers):
        issues.append("Expected layer markers are absent or disagree with the G-code header")
    if not plate["objects"] or not plate["filaments"]:
        review.append("Incomplete per-plate slice metadata; verify objects and material in Preview")
    if not config:
        review.append("G-code does not expose the expected settings block")
    changed = {}
    for key, actual in config.items():
        expected = settings.get(key)
        if isinstance(expected, list):
            expected = ";".join(str(v) for v in expected)
        if expected is not None and str(expected) != actual:
            changed[key] = {"project": expected, "gcode": actual}
    if changed:
        plate["settings_to_reconcile"] = changed
        review.append("Check plate overrides and regenerate if the stored slice is stale")
    preview = f"Metadata/plate_{index}.json"
    if preview in paths:
        preview_data = json.loads(archive.read(preview))
        boxes = preview_data.get("bbox_objects", [])
        plate["first_layer_bounds"] = [{"name": item.get("name"), "bbox": item.get("bbox")}
                                       for item in boxes]
        zone = rect_from_zone(settings.get("head_wrap_detect_zone", []))
        if zone:
            for item in boxes:
                if item.get("bbox") and overlaps(item["bbox"], zone):
                    review.append(f"Check first-layer bounds of {item.get('name')} against nozzle-check area {zone}")
    else:
        review.append("First-layer bounds unavailable in this package")
    return plate


def inspect(file, profiles):
    with ZipFile(file) as archive:
        if (bad := archive.testzip()) is not None:
            raise ValueError(f"Archive CRC failure at {bad}")
        paths = set(archive.namelist())
        settings = json.loads(archive.read("Metadata/project_settings.config"))
        layout = ET.fromstring(archive.read("Metadata/model_settings.config"))
        info = ET.Element("config")
        if "Metadata/slice_info.config" in paths:
            info = ET.fromstring(archive.read("Metadata/slice_info.config"))
        object_names = {obj.get("id"): metadata(obj).get("name") for obj in layout.findall("object")}
        planned = {int(metadata(p)["plater_id"]): p for p in layout.findall("plate")}
        sliced = {int(metadata(p)["index"]): p for p in info.findall("plate")}
        embedded = {int(m[1]) for name in paths if (m := re.fullmatch(r"Metadata/plate_(\d+)\.gcode", name))}
        blank = ET.Element("plate")
        plates = [inspect_plate(archive, idx, planned.get(idx, blank), sliced.get(idx, blank), settings, object_names)
                  for idx in sorted(planned.keys() | sliced.keys() | embedded)]
        keys = CHECK_SETTINGS + FILAMENT_SETTINGS + (
            "printer_model", "filament_settings_id", "filament_type", "print_sequence",
            "sparse_infill_pattern", "sparse_infill_density", "enable_support", "brim_type",
            "enable_prime_tower", "timelapse_type", "head_wrap_detect_zone",
        )
        issues = []
        if settings.get("printer_model") != "Bambu Lab A1 mini":
            issues.append("Verify the target printer; the project does not identify an A1 mini")
        if not plates:
            issues.append("No Bambu plate inventory found")
        return {"project": str(file), "settings": {k: settings.get(k) for k in keys},
                "installed_preset_comparison": stock_comparison(settings, profiles),
                "issues": issues, "plates": plates}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("project", type=Path)
    parser.add_argument("--profiles", type=Path, default=PROFILES, help="installed BBL profiles directory")
    args = parser.parse_args()
    try:
        report = inspect(args.project, args.profiles)
    except (OSError, BadZipFile, KeyError, ValueError, ET.ParseError) as exc:
        parser.exit(2, f"Could not inspect this Bambu 3MF: {exc}\n")
    print(json.dumps(report, indent=2))
    return int(bool(report["issues"]) or any(p["issues"] or p["status"] != "sliced" for p in report["plates"]))


if __name__ == "__main__":
    sys.exit(main())
