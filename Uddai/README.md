# Fashion Tech-Pack Generator Backend

Production-ready backend for AI-powered fashion tech-pack generator that converts body silhouette and skin undertone into tailor-executable garment technical flat sketches.

## Features

- **Silhouette-Aware Spec Generation**: Converts body shape into garment specifications
- **Technical Prompt Engineering**: Transforms specs into tailor-executable prompts
- **AI Image Generation**: Uses Gemini Nano Banana Pro image model `gemini-3-pro-image-preview` (with Stable Diffusion fallback)
- **Image Post-Processing**: Normalizes generated output to production PNG before export
- **PDF Export**: Professional tech-pack documentation
- **RESTful API**: FastAPI-based endpoints

## Architecture

```
Backend Pipeline:
User Input → Spec Generator → Prompt Builder → Image Generator → Post-Processor (PNG) → PDF Exporter
```

## Installation

1. Clone repository
2. Install dependencies:
```bash
pip install -r requirements.txt
```

3. Configure environment:
```bash
cp .env.example .env
# Edit .env and add your GEMINI_API_KEY
```

4. Run server:
```bash
python main.py
```

Server runs on `http://localhost:8000`

## API Endpoints

### POST /generate-spec
Generate garment specification JSON

**Request:**
```json
{
  "silhouette_type": "hourglass",
  "undertone": "warm",
  "manual_selection": {
    "sleeve": "3/4",
    "neckline": "V-neck",
    "garment_length": "midi",
    "motif_density": "high"
  }
}
```

**Response:**
```json
{
  "spec": {
    "neckline": {"type": "V-neck", "depth": "medium", "width": "medium"},
    "sleeve": {"length": "3/4", "cut": "fitted", "opening": "narrow"},
    ...
  },
  "status": "success"
}
```

### POST /generate-techprompt
Generate technical prompt from specification

**Request:** Same as /generate-spec

**Response:**
```json
{
  "spec": {...},
  "tech_prompt": "TECHNICAL GARMENT FLAT SKETCH...",
  "status": "success"
}
```

### POST /generate-sketch
Complete pipeline: Generate technical flat sketch with PDF

**Request:** Same as /generate-spec

**Response:**
```json
{
  "spec": {...},
  "tech_prompt": "...",
  "image_url": "/outputs/sketches/tech_sketch_20240225_143022.png",
  "image_path": "outputs/sketches/tech_sketch_20240225_143022.png",
  "pdf_url": "/outputs/pdfs/tech_pack_20240225_143022.pdf",
  "status": "success"
}
```

## Supported Inputs

### Silhouette Types
- `pear`
- `hourglass`
- `rectangle`
- `apple`
- `inverted_triangle`

### Undertones
- `warm`
- `cool`
- `neutral`
- `olive`

### Manual Selections (Optional)
- `sleeve`: Length/style override
- `neckline`: Neckline type override
- `garment_length`: Hemline override
- `motif_density`: Pattern density override

## Output Format

Technical flat sketches include:
- Front and back views
- CAD line style drawing
- Labeled neckline, sleeve, panels, darts, hemline
- Motif placement zones
- Construction annotations
- Seam lines and stitch indicators

## Tech Stack

- **Framework**: FastAPI
- **AI Models**: Gemini Pro (text), Gemini Nano Banana Pro (image), Stable Diffusion (fallback)
- **PDF Generation**: ReportLab
- **Image Processing**: Pillow

## Project Structure

```
.
├── main.py                 # FastAPI application
├── config.py              # Configuration settings
├── services/
│   ├── spec_generator.py  # Silhouette-to-spec converter
│   ├── prompt_builder.py  # Tech prompt generator
│   ├── image_generator.py # AI image generation
│   └── pdf_exporter.py    # PDF export functionality
├── outputs/
│   ├── sketches/          # Generated images
│   └── pdfs/              # Generated PDFs
├── requirements.txt       # Python dependencies
└── .env                   # Environment variables
```

## Development

Run in development mode:
```bash
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

API documentation available at:
- Swagger UI: `http://localhost:8000/docs`
- ReDoc: `http://localhost:8000/redoc`

## Production Deployment

1. Set production environment variables
2. Use production ASGI server:
```bash
gunicorn main:app -w 4 -k uvicorn.workers.UvicornWorker --bind 0.0.0.0:8000
```

3. Configure reverse proxy (nginx/Apache)
4. Enable HTTPS
5. Set up monitoring and logging

## License

Proprietary - All rights reserved
