"""A valid G-code checksum can coexist with a stale per-plate object inventory."""
import hashlib
import io
import sys
import unittest
from pathlib import Path
from xml.etree import ElementTree as ET
from zipfile import ZipFile

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "skills/finalize-3d-print/scripts"))
from inspect_3mf import inspect_plate


class PlateInventoryTest(unittest.TestCase):
    def test_missing_object_in_slice_metadata(self):
        layout = ET.fromstring("""<plate>
          <model_instance><metadata key="object_id" value="2"/>
            <metadata key="identify_id" value="17"/></model_instance>
          <model_instance><metadata key="object_id" value="3"/>
            <metadata key="identify_id" value="18"/></model_instance>
        </plate>""")
        sliced = ET.fromstring("""<plate>
          <object name="Base" identify_id="17" skipped="false"/>
          <filament id="1" used_g="0.3"/>
        </plate>""")
        gcode = b"""; total layer number: 1
; CHANGE_LAYER
M83
; FEATURE: Outer wall
; OBJECT_ID: 17
G1 X10 E1
; OBJECT_ID: 18
G1 X20 E1
"""
        with ZipFile(io.BytesIO(), "w") as archive:
            path = "Metadata/plate_1.gcode"
            archive.writestr(path, gcode)
            archive.writestr(path + ".md5", hashlib.md5(gcode).hexdigest())
            report = inspect_plate(archive, 1, layout, sliced, {}, {"2": "Base", "3": "Clip"})
            self.assertTrue(report["checksum_matches"])
            self.assertEqual(report["object_ids_with_verified_deposition"], ["17", "18"])
            self.assertTrue(any("inventory" in note for note in report["review"]))

            ET.SubElement(sliced, "object", name="Clip", identify_id="18", skipped="false")
            consistent = inspect_plate(archive, 1, layout, sliced, {}, {"2": "Base", "3": "Clip"})
            self.assertFalse(any("inventory" in note for note in consistent["review"]))


if __name__ == "__main__":
    unittest.main()
