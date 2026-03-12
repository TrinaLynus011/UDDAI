import importlib
from datetime import datetime
from pathlib import Path
from typing import Optional

import torch

from config import settings


class UddaiStableDiffusion:
    """Stable Diffusion generator used as fallback and input source for post-processing."""

    def __init__(self, output_dir: Optional[Path] = None):
        self.output_dir = output_dir or Path(settings.sketch_output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)
        self._pipeline = None

    def _get_pipeline(self):
        try:
            diffusers = importlib.import_module("diffusers")
            StableDiffusionPipeline = getattr(diffusers, "StableDiffusionPipeline")
        except ImportError as exc:
            raise RuntimeError(
                "Stable Diffusion fallback is enabled but 'diffusers' is not installed. "
                "Install requirements.txt to enable fallback generation."
            ) from exc

        if self._pipeline is None:
            dtype = torch.float16 if torch.cuda.is_available() else torch.float32
            self._pipeline = StableDiffusionPipeline.from_pretrained(
                settings.diffusion_model_id,
                torch_dtype=dtype,
            )
            self._pipeline = self._pipeline.to("cuda" if torch.cuda.is_available() else "cpu")
        return self._pipeline

    def generate_from_prompt(self, tech_prompt: str) -> Path:
        pipeline = self._get_pipeline()
        sd_prompt = (
            "technical garment flat sketch, CAD line drawing, black and white, "
            "front and back view, seam lines, stitch lines, dart annotations, "
            f"{tech_prompt}"
        )
        negative_prompt = (
            "photorealistic, painterly, colorful, fashion model, illustration style, "
            "3D render, dramatic lighting, shading"
        )

        image = pipeline(
            prompt=sd_prompt,
            negative_prompt=negative_prompt,
            num_inference_steps=40,
            guidance_scale=8.0,
            width=768,
            height=1024,
        ).images[0]

        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        file_path = self.output_dir / f"tech_sketch_sd_{timestamp}.png"
        image.save(file_path)
        return file_path
