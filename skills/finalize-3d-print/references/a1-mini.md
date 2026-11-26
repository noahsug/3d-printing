# Reviewing an A1 mini project in Bambu Studio

## Compare against the installed printer and filament profiles

Use the installed Bambu Studio version that will open or slice the project. On macOS the standard app bundle keeps Bambu profiles under `/Applications/BambuStudio.app/Contents/Resources/profiles/BBL`. Follow each profile's `inherits` and `include` entries. A saved project can name the stock preset while embedding older start, end, layer-change, timelapse or filament-change code. Inspect the differences. When a stock refresh is justified, use the installed preset and preserve intentional custom routines and process settings. [Bambu Studio A1 mini 0.4 mm machine profile](https://github.com/bambulab/BambuStudio/blob/master/resources/profiles/BBL/machine/Bambu%20Lab%20A1%20mini%200.4%20nozzle.json)

- The stock A1 mini has a 180 × 180 × 180 mm build volume. Verify the selected nozzle, which is replaceable, and the actual build plate. Compare first-layer wall and infill speeds separately, along with acceleration, extrusion widths, overhang speeds and material-limited flow. For example, the 0.20 mm standard process reviewed for the bucket used 50 mm/s first-layer walls and 105 mm/s first-layer infill. Use the matching installed process for the current job. [Bambu Studio 0.20 mm process](https://github.com/bambulab/BambuStudio/blob/master/resources/profiles/BBL/process/fdm_process_single_0.20.json)
- Check nozzle and bed temperatures for the **selected filament and plate**. Consider contact area, clean bed, first-layer speed and brim placement together. On an A1 mini the firmware manages bed leveling. Prusa's hardware-specific Z-adjustment procedures apply to their machines. [First-layer troubleshooting](https://help.prusa3d.com/article/first-layer-issues_1804)
- Inspect the installed machine's nozzle-clump detection area and keep physical printed material clear when applicable. The reviewed profile specifies the rear-right rectangle from (156, 152) to (180, 180) mm. A first-layer bounding box can flag a potential overlap. Confirm the actual overlap in Preview, including projecting parts that widen higher up. Check the enabled print sequence, supports, brims, layer photos and any plate-specific overrides.
- For an AMS lite job, verify material assignments and the intended AMS slots at send time. Saved logical tool indices are independent of the physically loaded slot. Separate grams in the object from per-filament job totals that include flushing and tower deposition. Verify actual switch order and height in the slice. A high-contrast black-to-white switch may require substantial flushing even for a tiny white feature. With remnants, quote the **total length** of that color and allow for the strand's position in the feed path and a margin. A photo can support a loop-count × circumference estimate when scaled. [A1 mini Combo guide, spool loading and AMS mapping](https://cdn1.bambulab.com/documentation/Quick%20Start%20Guide%20for%20A1%20mini%20Combo.pdf)

## Slice a candidate and verify it

Bambu Studio Preview works for interactive review. For repeatable checks on macOS, run the installed Studio CLI in a scratch directory with an absolute output directory. This example slices both occupied plates of a two-plate project. Inspect the installed CLI's help for version-specific options. Keep the current user's project as the input or copy it with any authorized edits into the scratch directory.

```sh
review_dir=$(mktemp -d)
project="/absolute/path/to/current project.3mf"
(
  cd "$review_dir" || exit 1
  mkdir sliced || exit 1
  "/Applications/BambuStudio.app/Contents/MacOS/BambuStudio" \
    --arrange 0 --orient 0 --slice 0 --outputdir "$review_dir/sliced" \
    --export-3mf reviewed.3mf "$project"
)
```

Read Studio's exit status, the output project and any `result.json`. Run the helper on the **output** 3MF. Its exit status is 0 when the basic archive, machine and plate checks pass, 1 for a reported issue or missing slice, and 2 for an unreadable or unsupported input. Intentional empty or skipped plates can be explained. It prints original slicer warnings and reports available preset and stored-settings comparisons. Pass `--profiles /path/to/BBL` for another local bundle. A checksum match confirms byte integrity. A fresh re-slice of the current design establishes that the toolpaths correspond to it.

In Preview, select the feature type and move the layer slider through first contact, layer transitions, critical small features, bridges and tool changes. For quantitative checks, `Metadata/plate_N.gcode` contains feature annotations and layer markers. Follow modal XYZ, relative or absolute extrusion, feed rates and G2/G3 arcs when measuring paths. Count actual extruding passes inside a thin wall and check that raised details have a supporting floor. Wall loop settings describe a target. Space can limit how many lines fit. [Design for FFF and fit](https://help.prusa3d.com/article/modeling-with-3d-printing-in-mind_164135) · [Arachne and thin strokes](https://help.prusa3d.com/article/arachne-perimeter-generator_352769) · [Bridging](https://help.prusa3d.com/article/poor-bridging_1802)

For multi-plate projects, reconcile the intended objects with the per-plate object inventory, omitted objects, color sequences and slice estimates. A “Traditional timelapse” advisory on this printer concerns surface quality **if the recording is enabled**. Resolve warnings in their job context. When physical fit, snap retention, adhesive strength or hot environments are decisive, give a targeted dry fit, coupon or installation check.
