# AstraGame — mobile visual lab

A first, deliberately small and reversible art-direction test. The same coastal diorama is interpreted three ways, in real editable geometry rather than AI screenshots.

- **Porcelain Tide** — glazed ceramic forms, cobalt inlay, pale jade and a warm timber accent.
- **Woodblock Coast** — cream, indigo and rust, etched linework, keylines and graphic wave marks.
- **Lantern Nocturne** — a cool blue world, amber lanterns and restrained bioluminescent details.

## Try it
1. Import `project.godot` in Godot **4.8** and run it (F6 on the main scene or F5).
2. Use buttons 01–03 or keyboard 1–3 to change direction. Drag to orbit, scroll to zoom. Touch drag also orbits.
3. The GLB assets are generated in Blender with `tools/build_art.py`. They share geometry but include distinct material and detail treatments.

```sh
blender -b --python tools/build_art.py
godot --headless --editor --import --quit
godot --headless --script res://tools/smoke.gd
```

## What is verified, and what isn't
The three assets are real GLB meshes and materials, imported into a Godot Compatibility-renderer project. The headless smoke test loads and switches each scene. Included preview images are offline CPU Cycles renders of those same assets: studio lights and backdrop are not included in the game geometry. They are art targets, **not direct Godot screenshots** and not proof of iPhone rendering speed.

The generator batches static geometry by material to limit draw overhead. A production implementation would profile actual GPU time, frame pacing, memory, battery/thermal behaviour and different device generations, then tune shadow and screen resolution, culling, texture compression and LOD. There is no iOS export, signing, continuous CI or TestFlight deployment configured in this experiment.

No external assets. All geometry is procedurally generated and editable through the included script.

## Offline preview gallery

![Porcelain Tide](previews/01_porcelain.jpg)
![Woodblock Coast](previews/02_woodblock.jpg)
![Lantern Nocturne](previews/03_nocturne.jpg)
