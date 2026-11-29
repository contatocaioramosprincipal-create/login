# AXIS Studio Hybrid — phase 1
Python 3.11+ and FFmpeg/FFprobe on PATH. No new paid service.
Run: python engine.py MEDIA_ROOT catalog.json recipe.json output.mp4
Recipe: {"mode":"test","size":[720,1280],"shots":[{"id":"v1","start":0,"duration":2}]}
Catalog entries contain id, relative path, sha256, status. Production also requires source, native_height, license and genuine visual/anatomy/rights review references; CC BY needs attribution. Keep the production catalog under trusted reviewer control. No assets are automatically promoted. The old V1 is a candidate only; rejected V2 must not be used.
Benchmark: python benchmark.py MEDIA_ROOT NEW_RESULTS_DIR (requires the two prior MP4s at their original filenames; not included in repository).
The engine cuts, normalizes and joins pre-rendered clips, checks full decode and writes a report. Audio is currently intentionally omitted; mixing, captions, transitions, selection, cache/download, nighttime runner and Jarvis integration are not implemented. No master scene or gold asset is claimed. The benchmark was on the chat runtime, not CASALRAMOS. Do not publish medical visuals without independent clinical and rights review.
