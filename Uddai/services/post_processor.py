from datetime import datetime
from pathlib import Path
from typing import Union

from PIL import Image

from config import settings


class ImagePostProcessor:
    """Normalize generated sketch outputs into production-ready PNG files."""

    def __init__(self):
        self.output_dir = Path(settings.sketch_output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)

    def to_png(self, image_input: Union[str, Path, bytes], filename_prefix: str = "tech_sketch") -> Path:
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        output_path = self.output_dir / f"{filename_prefix}_{timestamp}.png"

        if isinstance(image_input, (str, Path)):
            src = Path(image_input)
            if src.suffix.lower() == ".png":
                img = Image.open(src)
            else:
                img = Image.open(src).convert("RGBA")
        else:
            from io import BytesIO

            img = Image.open(BytesIO(image_input)).convert("RGBA")

        img.save(output_path, format="PNG", optimize=True)
        return output_path
