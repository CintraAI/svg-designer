"""
Data models for SVG Designer
"""

from typing import Optional
from pydantic import BaseModel, Field


class SVGGenerationRequest(BaseModel):
    """Request model for SVG generation from text description"""
    api_key: str = Field(..., description="OpenAI API key for image generation")
    description: str = Field(..., description="Natural language description of the desired logo/icon")
    style: Optional[str] = Field(default=None, description="Style preference: modern, classic, minimalist, tech, creative, abstract")
    color_palette: Optional[str] = Field(default=None, description="Color preference: vibrant, monochrome, pastel, bold, neutral")
    size: str = Field(default="1024x1024", description="Image size for generation (1024x1024, 512x512, 256x256)")
    num_variants: int = Field(default=1, description="Number of image variants to generate (1-3)")
    vector_quality: str = Field(default="high", description="Vectorization quality: high, medium, fast")
    preprocess: bool = Field(default=True, description="Apply noise reduction preprocessing before vectorization")
    preprocess_colors: int = Field(default=10, description="Number of colors for k-means preprocessing (4-20)")
    preprocess_window: int = Field(default=5, description="Window size for majority filter (3, 5, 7)")
    preprocess_passes: int = Field(default=2, description="Number of majority filter passes (1-4)")