from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Application settings"""

    model_config = SettingsConfigDict(env_file=".env", case_sensitive=False, extra="ignore")

    gemini_api_key: str = ""

    host: str = "0.0.0.0"
    port: int = 8000

    gemini_text_model: str = "gemini-1.5-pro"
    gemini_image_model: str = "gemini-3-pro-image-preview"
    response_modalities: str = "IMAGE"
    image_size: str = "2K"
    aspect_ratio: str = "3:4"

    sketch_output_dir: str = "outputs/sketches"
    pdf_output_dir: str = "outputs/pdfs"

    diffusion_model_id: str = "runwayml/stable-diffusion-v1-5"
    enable_diffusion_fallback: bool = True
    diffusion_num_inference_steps: int = 6
    diffusion_guidance_scale: float = 6.0
    diffusion_width: int = 384
    diffusion_height: int = 512
    diffusion_prompt_max_chars: int = 220


settings = Settings()
