from enum import Enum
from pathlib import Path
from typing import Any, Dict, Optional

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel
import uvicorn

from config import settings
from services import ImageGenerator, ImagePostProcessor, PDFExporter, PromptBuilder, SpecGenerator

app = FastAPI(title="Fashion Tech-Pack Generator API", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

spec_generator = SpecGenerator()
prompt_builder = PromptBuilder()
image_generator = ImageGenerator()
post_processor = ImagePostProcessor()
pdf_exporter = PDFExporter()

Path("outputs").mkdir(parents=True, exist_ok=True)
app.mount("/outputs", StaticFiles(directory="outputs"), name="outputs")


class SilhouetteType(str, Enum):
    pear = "pear"
    hourglass = "hourglass"
    rectangle = "rectangle"
    apple = "apple"
    inverted_triangle = "inverted_triangle"


class UndertoneType(str, Enum):
    warm = "warm"
    cool = "cool"
    neutral = "neutral"
    olive = "olive"


class ManualSelection(BaseModel):
    sleeve: Optional[str] = None
    neckline: Optional[str] = None
    garment_length: Optional[str] = None
    motif_density: Optional[str] = None


class GenerateRequest(BaseModel):
    silhouette_type: SilhouetteType
    undertone: UndertoneType
    manual_selection: Optional[ManualSelection] = None


class GenerateSpecResponse(BaseModel):
    spec: Dict[str, Any]
    status: str


class GeneratePromptResponse(BaseModel):
    spec: Dict[str, Any]
    tech_prompt: str
    status: str


class GenerateSketchResponse(BaseModel):
    spec: Dict[str, Any]
    tech_prompt: str
    image_url: str
    image_path: str
    pdf_url: Optional[str] = None
    generator: str
    status: str


@app.get("/")
async def root():
    return {"message": "Fashion Tech-Pack Generator API", "status": "running"}


@app.post("/generate-spec", response_model=GenerateSpecResponse)
async def generate_spec(request: GenerateRequest) -> GenerateSpecResponse:
    """Generate garment specification JSON from silhouette and undertone"""
    try:
        spec = await spec_generator.generate(
            silhouette_type=request.silhouette_type.value,
            undertone=request.undertone.value,
            manual_selection=request.manual_selection.model_dump() if request.manual_selection else None
        )
        return GenerateSpecResponse(spec=spec, status="success")
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/generate-techprompt", response_model=GeneratePromptResponse)
async def generate_techprompt(request: GenerateRequest) -> GeneratePromptResponse:
    """Generate technical prompt from specification"""
    try:
        spec = await spec_generator.generate(
            silhouette_type=request.silhouette_type.value,
            undertone=request.undertone.value,
            manual_selection=request.manual_selection.model_dump() if request.manual_selection else None
        )
        tech_prompt = prompt_builder.build(spec)
        return GeneratePromptResponse(spec=spec, tech_prompt=tech_prompt, status="success")
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/generate-sketch", response_model=GenerateSketchResponse)
async def generate_sketch(request: GenerateRequest) -> GenerateSketchResponse:
    """Complete pipeline: spec -> prompt -> technical flat sketch"""
    try:
        spec = await spec_generator.generate(
            silhouette_type=request.silhouette_type.value,
            undertone=request.undertone.value,
            manual_selection=request.manual_selection.model_dump() if request.manual_selection else None
        )

        tech_prompt = prompt_builder.build(spec)

        image_result = await image_generator.generate(tech_prompt)

        if not image_result.get("image_path"):
            raise HTTPException(status_code=502, detail="Image generation failed")

        processed_png_path = post_processor.to_png(image_result["image_path"], filename_prefix="tech_flat")
        public_image_url = f"/outputs/sketches/{processed_png_path.name}"

        pdf_path = None
        pdf_fs_path = pdf_exporter.export(image_path=str(processed_png_path), spec=spec, tech_prompt=tech_prompt)
        pdf_url = f"/outputs/pdfs/{Path(pdf_fs_path).name}"
        pdf_path = pdf_url

        return GenerateSketchResponse(
            spec=spec,
            tech_prompt=tech_prompt,
            image_url=public_image_url,
            image_path=str(processed_png_path),
            pdf_url=pdf_path,
            generator=image_result.get("generator", "unknown"),
            status=image_result.get("status", "success"),
        )
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/health")
async def health_check():
    return {
        "status": "healthy",
        "models": {
            "text": settings.gemini_text_model,
            "image": settings.gemini_image_model,
            "diffusion_fallback": settings.enable_diffusion_fallback,
        },
        "services": ["spec_generator", "prompt_builder", "image_generator", "post_processor", "pdf_exporter"],
    }


if __name__ == "__main__":
    uvicorn.run(app, host=settings.host, port=settings.port)
