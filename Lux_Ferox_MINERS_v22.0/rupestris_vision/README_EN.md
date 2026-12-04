# RUPESTRIS VISION — lot 55 (v6.4)

Offline classical computer vision: PNG/JPEG decoding, heuristic RGB segmentation (red excess >=45), visibility masks, 4-connected components and interior edges. For the 48×48 benchmark only, IoU matching against three templates and four right-angle rotations, with abstention (IoU >=0.65, margin >=0.10). Unknown pixels are not background. Masks can fragment components.

From the root with Python, NumPy, SciPy and Pillow: `python -m rupestris_vision` runs the benchmark; `python -m rupestris_vision path/photo.jpg` analyzes a local file (16 MiB, max 2048 pixels per axis), returning its SHA-256 and descriptors only. The local CLI assumes all pixels visible; explicit masks are supported by the Python `describe(rgb, visible)` API. No historical classification or editing of the original photo.

Benchmark: 12 synthetic images, 3 shapes, 4 rotations/noise seeds, 6 masks obscuring 25% of pixels. 12 correct classifications, 83 false positive and 0 false negative visible pixels, minimum IoU 0.971279. No exact masks. Neutral negative control abstains. Illustrative thresholds, not external calibration. Example images are synthetic; convert 0/255 visibility PNGs to boolean arrays.

`SOURCES.json` records public references and limitations. Two Wikimedia binary download routes failed. RAAP is structured data, not a verified raw photo collection. No real rock art image was computationally analyzed. RGB candidates do not establish pigment identity or age. No CNN, validated archaeological segmentation or generative reconstruction. Errors are preserved in TERRIL.
