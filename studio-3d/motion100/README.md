# AXIS Motion100 v2

Internal candidate library. 100 original source hashes and previews preserved. 30 selected source-native excerpts, 1280x720, 30 fps, 45 frames (1.5 seconds). This is not 30 complete source compositions nor 1080p-native masters. The 50-second showreel is an internal technical demonstration; demo logos and text require replacement and asset-level rights review before commercial release.

## Reproduction
- Linux CPU worker, Python 3, Pillow, FFmpeg/FFprobe, Chromium, Node/npm; DejaVu fonts installed by the OS.
- Restore the pinned repositories and exact adapters using restore.py, manifest.json and checkpoint.json under /workspace/axis100-v2. Install repository-specific dependencies. For Shotcraft use template/ and @remotion/motion-blur@4.0.484. Use the correct axis-root.tsx from checkpoint and native runner in each project (shotcraft/template, opus, marketing).
- Run node axis-native-angle.cjs shotcraft (or opus, marketing) in the matching project. Use optional asset IDs to rerender selected assets. Existing validated assets are preserved; axis100_catalog.py checks SHA, dimensions and FPS. Generate candidate-catalog.json: python axis100_catalog.py . candidate-catalog.json.
- Restore previews and native media from private R2. The stock and SFX files must be staged from existing Axis asset storage; their source metadata is recorded in factory.py. Run python factory.py. No production promotion or commercial publication is automatic.
- Existing hybrid engine integration: two-clip test and candidate rejection verified. Local installation remains separate; do not bypass the Gold gate.
- Private R2: axis-source-vault/renders/axis100-recovery-20261201/ and renders/axis100-production-v2/. Transfer authorization is intentionally not bundled.
