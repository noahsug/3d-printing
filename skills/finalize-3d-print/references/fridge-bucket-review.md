# Worked review of the fridge-mounted purge bucket

The brief was a removable black bucket, a continuous raised black smile, a white top rim, the original clip-on chute, and a perforated black cradle with two solid tape pads. The printer was an A1 mini with a 0.4 mm nozzle, textured PEI plate, PLA, and an AMS lite. White filament was scarce. A separate reviewer examined the original saved project and toolpaths before the final fixes.

| Finding | Decision and verification |
| --- | --- |
| A first-layer wall override raised the speed to 90 mm/s. The small chute had the least bed contact of the three parts. | Restored the installed process's 50 mm/s wall speed. Checked the emitted first-layer outer-wall moves on both plates. First-layer infill retained its own 105 mm/s setting. |
| The saved machine and filament-change routines were older than the installed profiles. The tower footprint overlapped the rear-right nozzle-check area. | Refreshed the printer and PLA settings and restored stock overhang and travel speeds. Moved the prime tower to the rear-left. Checked the final tower footprint including its brim against the entire height of the models. Clearance was 6.5 mm to the chute and 19.3 mm to the bucket. |
| The thin sloping front and the smile were plausible places for missing extrusion. | Compared Classic and Arachne slices. Kept Classic after finding two wall passes through the center of the front from layer 8 through 250. Layers 1–5 formed the floor, and layers 6–7 printed the continuous outline and face in black. |
| An overhang or a narrow bridge could have justified generated support. | Checked the cross-sections for newly starting islands and inspected the actual bridge paths. The slicer labeled some interior lines spanning cradle infill as bridges. Both plates could print in the existing orientations with generated supports off. |
| A bracket can fit when seated and still interfere during removal. | Measured approximately 1,556 mm² of bearing area, 0.8 mm of side clearance and 1.7 mm of forward travel to the stops. A 6 mm lift clears the retainers. Each 34 × 40 mm flat pad accepts one strip of 1.2-inch tape cut to 40 mm. |
| A small amount of white in the model could still consume the remnant during a switch. | The final slice makes one black-to-white change after 242 black layers. The final eight layers print the rim. The rim itself uses about 0.85 g of white. The plate budgets 1.46 g or 48 cm of white in total. |

The verified estimate for the bucket and chute was 2 h 9 min, 46.74 g black and 1.46 g white. The cradle plate was 1 h 47 min and 31.10 g black. Its traditional-timelapse advisory mattered only if recording was enabled. Both plates were re-sliced, their G-code checksums were verified, and all part meshes were compared with the original before replacing the existing project.

The digital review established nominal fit and layer coverage. The outstanding physical checks were bucket removal, adhesive grip on the actual fridge, and clearance to the moving bed and cable. These measurements and settings describe this particular job.
