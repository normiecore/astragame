# AstraGame — Print Atlas / playable art lab

Three interactive 2D Godot samples based on Daz’s Round 2 picks #01, #06, and #09.

- **Saltworks:** tap an outer bed or its sluice to toggle water flow. The bed fills/drains in real time.
- **Kelp Lines:** tap or drag to steer the boat along ropes; nearby kelp clumps get harvested and the visible cargo count changes.
- **Shorebirds:** tap or drag the influence field; 680 live batched bird instances respond and continue moving in a spiral.

Each background, frond, and bird stamp is original programmatically authored artwork; none of the AI concept screenshots is used as a static scene. Regenerate the asset textures using the corresponding Python scripts in `tools/` (Pillow and NumPy).

## Run
Open `atlas/project.godot` (or the project.godot in this directory) in **Godot 4.8**, then F5. Choose tabs 01/06/09 at the bottom, use touch or mouse, or press 1/2/3 to switch.
The project is designed around a portrait 720×1440 viewport and Godot's Compatibility renderer. It is a visual/mechanic prototype, not a full game.

## Tests
```sh
godot --headless --path atlas --editor --import --quit
godot --headless --path atlas --script res://tools/smoke.gd
```

Local smoke tests verified the salt gate state and fill progression, moved the kelp boat and harvested nine plants, and moved the flock's centre and individual birds (680 instances). Actual iPhone frame rate, thermal performance and real touch ergonomics are not yet verified. The optional CI capture uses a desktop virtual display and software rendering for real engine screenshots, not an iPhone performance test. No TestFlight/signing/distribution is configured.
