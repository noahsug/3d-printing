# 3D printing on the Bambu Lab A1 mini

I use `finalize-3d-print` to give a Bambu Studio project one last look before I hit **Print plate**. It checks what the slicer will put on each plate, whether the parts have room to fit and move, and how much of each color the AMS lite will use.

I wrote it while making a purge bucket for the side of my fridge. I was nearly out of white PLA. The white rim itself needed **0.85 g**, but the slice called for **1.46 g** once the color change was included. The review also caught a prime tower sitting in the corner the A1 mini uses to check its nozzle. [Read the bucket review](skills/finalize-3d-print/references/fridge-bucket-review.md).

## Use it with Codex

On macOS or Linux, clone the repo and link the skill into your personal skills folder.

```sh
git clone https://github.com/noahsug/3d-printing.git
cd 3d-printing
mkdir -p ~/.codex/skills
ln -s "$PWD/skills/finalize-3d-print" ~/.codex/skills/
```

Save your Bambu Studio project, then give Codex the file and a question about the print.

> Use $finalize-3d-print on `bucket.3mf`. Can I print both plates with 2 g of white PLA left? Just review it for now.

If you ask for fixes, the skill calls for re-slicing the affected plates and checking the result before updating your project.

## Inspect a slice from the terminal

From the repo root, run the read-only inspector with Python 3.8 or newer. It uses the standard library.

```sh
python3 skills/finalize-3d-print/scripts/inspect_3mf.py "bucket.3mf"
```

The JSON report lists each plate’s objects, filament estimates and slicer warnings. It also flags missing toolpaths and checks the stored G-code checksums. On macOS it looks for profiles in the standard Bambu Studio app bundle. For another installation, pass `--profiles /path/to/BBL`. [A1 mini profile and slicing notes](skills/finalize-3d-print/references/a1-mini.md).
