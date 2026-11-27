---
name: finalize-3d-print
description: Review a design and its Bambu Studio slice before printing on an A1 mini. Use for print-readiness checks, independent review of fit and toolpaths, material budgets, or final fixes to an existing 3MF project.
---

# Finalize a 3D print

Answer the practical question “Would you print this file on this printer?” Work from the user's current project, its intended use, and the saved toolpaths for each intended plate. Use the A1 mini as the machine baseline. Verify the actual nozzle, plate, filament, feed source and critical physical constraints for this job.

## Establish what will print

- Identify the active project and whether the open Studio window has newer edits than the file on disk. Preserve the user's plate layout, color scheme and functional interfaces. For a review-only request, keep the project read-only.
- Run the bundled **read-only** helper from the skill directory. It uses Python 3.8+ and its standard library. It inventories named plates, checks stored G-code and compares selected settings with locally installed presets. Open the plate findings, advisories and slicer warnings even when the command succeeds.

  ```sh
  python3 scripts/inspect_3mf.py "/absolute/path/to/project.3mf"
  ```

- An unsliced project, a stale plate or an STL provides geometry evidence only. Slice the intended plates in a temporary directory to assess printability. The helper reports depositions it recognized, checksum integrity and settings discrepancies. Its exit status summarizes the automated checks. Review the actual paths that create the important features. See [A1 mini profiles, slicing and interpretation](references/a1-mini.md).

## Challenge the design

Favor the simplest design that meets the user's goals. Walk through every component and each distinct feature on it. Ask what would change if you left it out during printing, assembly or use, or in the finished appearance. Preserve the appearance the user chose. Add decorative features only when the user asks for them.

For each useful feature, ask whether existing geometry could do the same job equally well. For example, a contact may be essential even when the extra material carrying it can go. Check where the contact would move and what travel or clearance it still needs. If the simpler version works, recommend it in the final review. If equivalence is uncertain, name the measurement or fit test that would settle it.

In a review-only pass, point out what can go and why. When making fixes, remove purposeless geometry and consolidate redundant features after verifying that the remaining design preserves function and the user's chosen appearance.

Pick the most plausible way this particular print could fail and identify what measurement would expose it. The following checks apply according to the job.

| Question | Evidence to inspect |
| --- | --- |
| Will it fit and function? | Apply component **and** build transforms, verify units and compare critical mating features in their installed orientation. Measure clearance in the tight directions, contact area, fastener alignment and the full insertion or removal path. Compare source geometry where the user expects a stock interface. |
| Will it carry the intended load? | Trace the load through the part into the support. Check thin sections, cantilever roots, layer direction, screw or snap engagement and leverage. For adhesive mounts, verify there is an uninterrupted flat pad sized to the tape. Leave adhesion, service temperature and load capacity as physical unknowns where evidence ends. |
| Will every feature print? | Check bed contact and islands, the **first** layer of each new feature, and the layers immediately below it. Measure unsupported spans and anchors. Inspect both endpoints of a bridge and where its strand runs over infill. Check thin walls, lettering, raised marks, holes and shell thickness in actual extrusion paths. |
| Will the edges look and feel finished? | Follow both sides of each exposed rim, lip or handled edge around its full outline. At changes of direction, compare the inner and outer contours for a step, pointed tip or sudden change in wall thickness. Check each matching corner individually. In Preview, inspect the extrusion widths, gap fill and seam positions on the visible layer and the layers beneath. Two uninterrupted perimeter loops can still leave a sliver between them. Report the location and likely appearance of each defect. |
| Will everything clear? | Check the bed, clamp or keep-out zones, prime tower **including its brim**, and the full projected model at higher layers. By-object printing also needs toolhead clearance around completed objects. For printer-mounted accessories, check bed travel, moving cables and toolhead travel in the installed location. |
| Is the proposed change an improvement? | Compare two slices when the outcome is ambiguous, such as Classic versus Arachne walls or local support versus rotating the part. Compare the weakest feature first, then surface quality, material use and time. Preserve a working setting when the alternative has no demonstrated benefit. |

If a visible corner prints poorly, compare the CAD outline with the deposited paths at that spot. A step present in the model calls for a geometry change. For an exposed bend, try a smooth inner and outer curve with consistent wall thickness. Preserve any corner needed for mating or clearance. If perimeter starts stack there, test a less visible seam position in a scratch slice and check where the seams actually land.

## Review independently and close the loop

During a full print finalization, have a separate reviewer examine the original artifact read-only when delegation is available and authorized. Give them the project, printer, constraints and intended use. Ask them which features they would remove or combine and why. Have them challenge fit, strength, layer support, plate clearance and material estimates with measurements or specific layers. Collect their findings before sharing your proposed fixes. When a separate reviewer is unavailable, do a second falsification pass and describe it as a self-review.

For each finding, establish whether it actually affects this project. Separate a blocked print, an avoidable quality risk, an optional optimization and a question a physical test must settle. If the user asked for fixes, apply the smallest evidenced changes to a temporary project copy, re-slice every affected plate, and verify the final package. Recheck geometry, colors, placements, plate identities, warnings and the specific failing layers. Replace the current project in place after checking it has not changed on disk during review. Keep alternate slices in temporary storage.

Give a print recommendation, the changes and why they matter, estimated time and filament per plate, and the most useful physical check before printing or installation. The print-readiness workflow ends at the verified file. Sending a job to the printer is a separate user action or request.

The [fridge bucket review](references/fridge-bucket-review.md) shows how this process caught real issues in a two-plate project and how the final file was verified.
