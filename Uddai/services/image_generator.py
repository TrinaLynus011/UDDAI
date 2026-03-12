from datetime import datetime
from pathlib import Path
from typing import Any, Dict, Optional

import google.generativeai as genai
from PIL import Image

from config import settings
from uddai_stable_diffusion import UddaiStableDiffusion

class ImageGenerator:
    """Generate technical flat sketch using Gemini Nano Banana Pro Image API"""
    
    def __init__(self):
        if settings.gemini_api_key:
            genai.configure(api_key=settings.gemini_api_key)
        self.output_dir = Path(settings.sketch_output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)
        self.diffusion_fallback = UddaiStableDiffusion(self.output_dir)
    
    async def generate(self, tech_prompt: str) -> Dict[str, Any]:
        """Generate technical flat sketch image using diffusion base + Gemini refinement."""

        base_image_path = self.diffusion_fallback.generate_from_prompt(tech_prompt)
        base_timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")

        if not settings.gemini_api_key:
            return {
                "image_path": str(base_image_path),
                "image_url": f"/outputs/sketches/{base_image_path.name}",
                "status": "success_base_only",
                "timestamp": base_timestamp,
                "generator": "stable_diffusion",
            }

        try:
            model = genai.GenerativeModel(
                model_name=settings.gemini_image_model,
                generation_config={
                    "response_modalities": [settings.response_modalities],
                    "image_size": settings.image_size,
                    "aspect_ratio": settings.aspect_ratio,
                    "temperature": 0.2,
                }
            )
            
            # Enhanced prompt for technical drawing
            enhanced_prompt = f"""
BASE IMAGE PROVIDED:
- Use the provided diffusion draft as structure reference.
- Preserve garment geometry, panel logic, and silhouette intent.

{tech_prompt}

CRITICAL REQUIREMENTS:
- This is a TECHNICAL FLAT SKETCH, not a fashion illustration
- Black and white line drawing only
- No shading, no rendering, no artistic effects
- Clean CAD-style technical drawing
- All labels must be clearly readable
- Professional pattern-making quality
- Suitable for tailor execution
"""

            reference_img = Image.open(base_image_path).convert("RGB")
            response = model.generate_content([enhanced_prompt, reference_img])

            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"tech_sketch_refined_{timestamp}.png"
            filepath = self.output_dir / filename

            image_bytes = self._extract_image_bytes(response)
            if not image_bytes:
                raise ValueError("Gemini response did not contain image bytes")

            with open(filepath, "wb") as f:
                f.write(image_bytes)

            return {
                "image_path": str(filepath),
                "image_url": f"/outputs/sketches/{filename}",
                "status": "success",
                "timestamp": timestamp,
                "generator": "stable_diffusion+gemini",
                "base_image_path": str(base_image_path),
            }

        except Exception as e:
            return {
                "image_path": str(base_image_path),
                "image_url": f"/outputs/sketches/{base_image_path.name}",
                "status": "success_base_fallback",
                "timestamp": base_timestamp,
                "generator": "stable_diffusion",
                "fallback_reason": f"Gemini refinement failed: {e}",
            }

    @staticmethod
    def _extract_image_bytes(response: Any) -> Optional[bytes]:
        if hasattr(response, "image") and response.image:
            return response.image

        if hasattr(response, "parts"):
            for part in response.parts:
                inline = getattr(part, "inline_data", None)
                if inline and getattr(inline, "data", None):
                    return inline.data

        candidates = getattr(response, "candidates", None)
        if candidates:
            for candidate in candidates:
                content = getattr(candidate, "content", None)
                if not content:
                    continue
                for part in getattr(content, "parts", []) or []:
                    inline = getattr(part, "inline_data", None)
                    if inline and getattr(inline, "data", None):
                        return inline.data

        return None

    async def _fallback_stable_diffusion(self, tech_prompt: str, error_message: str = "") -> Dict[str, Any]:
        filepath = self.diffusion_fallback.generate_from_prompt(tech_prompt)
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        return {
            "image_path": str(filepath),
            "image_url": f"/outputs/sketches/{Path(filepath).name}",
            "status": "success_fallback",
            "timestamp": timestamp,
            "generator": "stable_diffusion",
            "fallback_reason": error_message,
        }
