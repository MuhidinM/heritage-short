"""Kaggle kernel: Wan 2.2 TI2V-5B image-to-video for every job in the input dataset.

Pushed by pipeline/shots.py. Reads /kaggle/input/heritage-wan-inputs/{jobs.json,<id>.png},
writes /kaggle/working/<id>.mp4 and timings.json. Runs on GPU T4 x2 (16 GB each, no bf16),
so it drafts at 480p in float16 with CPU offload.
"""

import json
import subprocess
import sys
import time
from pathlib import Path

import socket  # noqa: E402

try:  # fail fast with a clear message: model weights and packages both need internet
    socket.create_connection(("huggingface.co", 443), timeout=10).close()
except OSError as exc:
    raise SystemExit(f"NO INTERNET in this Kaggle session ({exc}). Phone-verify the account and enable Internet.")

subprocess.run([sys.executable, "-m", "pip", "install", "-q", "-U", "diffusers>=0.35", "transformers", "accelerate", "ftfy", "imageio-ffmpeg"], check=True)

import torch  # noqa: E402
from diffusers import AutoencoderKLWan, WanImageToVideoPipeline  # noqa: E402
from diffusers.utils import export_to_video, load_image  # noqa: E402

IN = next(Path("/kaggle/input").glob("*heritage-wan-inputs*"))
OUT = Path("/kaggle/working")
spec = json.loads((IN / "jobs.json").read_text(encoding="utf-8"))

WIDTH, HEIGHT, FRAMES, FPS, STEPS = 832, 480, 81, 16, 20  # 81 frames at 16 fps = ~5 s per clip
NEGATIVE = "blurry, distorted face, extra fingers, deformed hands, text, watermark, flicker, photorealistic"

vae = AutoencoderKLWan.from_pretrained(spec["model"], subfolder="vae", torch_dtype=torch.float32)
pipe = WanImageToVideoPipeline.from_pretrained(spec["model"], vae=vae, torch_dtype=torch.float16)
pipe.enable_model_cpu_offload()
pipe.vae.enable_tiling()

timings = {}
for job in spec["jobs"]:
    t0 = time.time()
    image = load_image(str(IN / f"{job['id']}.png")).resize((WIDTH, HEIGHT))
    generator = torch.Generator("cpu").manual_seed(int(job["seed"]))
    frames = pipe(image=image, prompt=job["prompt"], negative_prompt=NEGATIVE, height=HEIGHT, width=WIDTH,
                  num_frames=FRAMES, num_inference_steps=STEPS, guidance_scale=5.0, generator=generator).frames[0]
    export_to_video(frames, str(OUT / f"{job['id']}.mp4"), fps=FPS)
    timings[job["id"]] = round(time.time() - t0, 1)
    print(job["id"], timings[job["id"]], "s", flush=True)
    (OUT / "timings.json").write_text(json.dumps({"width": WIDTH, "height": HEIGHT, "frames": FRAMES, "fps": FPS,
                                                  "steps": STEPS, "seconds": timings}, indent=2))
