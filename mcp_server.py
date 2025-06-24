#!/usr/bin/env python3
"""
SVG Designer MCP Server
Transform text descriptions into professional SVG logos and icons
"""

import os
from typing import Dict, List, Optional, Any

from fastmcp import FastMCP

from src.models import SVGGenerationRequest
from src.svg_generator import SVGGenerator
from src.svg_cleaner import SVGCleaner

mcp = FastMCP("SVG Designer")

# Initialize generator
svg_generator = None

def get_svg_generator():
    """Lazy initialization of SVG generator"""
    global svg_generator
    if svg_generator is None:
        svg_generator = SVGGenerator()
    return svg_generator

@mcp.tool()
async def generate_svg_from_description(
    api_key: str,
    description: str,
    style: Optional[str] = None,
    color_palette: Optional[str] = None, 
    size: str = "1024x1024",
    num_variants: int = 1,
    vector_quality: str = "high",
    preprocess: bool = True,
    preprocess_colors: int = 10,
    preprocess_window: int = 5,
    preprocess_passes: int = 2
) -> Dict[str, Any]:
    """Generate professional SVG logos/icons from natural language descriptions using AI image generation + vectorization.
    
    Args:
        api_key: OpenAI API key for image generation
        description: Natural language description of the desired logo/icon
        style: Optional style preference (modern, classic, minimalist, tech, creative, abstract)
        color_palette: Optional color preference (vibrant, monochrome, pastel, bold, neutral)
        size: Image size for generation (1024x1024, 512x512, 256x256)
        num_variants: Number of variants to generate (1-3)
        vector_quality: Vectorization quality (high, medium, fast)
        preprocess: Apply noise reduction preprocessing before vectorization
        preprocess_colors: Number of colors for k-means preprocessing (4-20)
        preprocess_window: Window size for majority filter (3, 5, 7)
        preprocess_passes: Number of majority filter passes (1-4)
    
    Returns:
        Dictionary with success status, SVG variants, and metadata
    """
    
    request = SVGGenerationRequest(
        api_key=api_key,
        description=description,
        style=style,
        color_palette=color_palette,
        size=size,
        num_variants=max(1, min(num_variants, 3)),
        vector_quality=vector_quality,
        preprocess=preprocess,
        preprocess_colors=max(4, min(preprocess_colors, 20)),
        preprocess_window=preprocess_window if preprocess_window in [3, 5, 7] else 5,
        preprocess_passes=max(1, min(preprocess_passes, 4))
    )
    
    return await get_svg_generator().generate_svg(request)

@mcp.tool()
async def convert_image_to_svg(
    image_base64: str,
    quality: str = "high",
    preprocess: bool = True,
    preprocess_colors: int = 10,
    preprocess_window: int = 5,
    preprocess_passes: int = 2
) -> Dict[str, Any]:
    """Convert a base64-encoded PNG/JPEG image directly to SVG using vectorization.
    
    Args:
        image_base64: Base64-encoded image data (with data:image prefix)
        quality: Vectorization quality (high, medium, fast)
        preprocess: Apply noise reduction preprocessing before vectorization
        preprocess_colors: Number of colors for k-means preprocessing (4-20)
        preprocess_window: Window size for majority filter (3, 5, 7)
        preprocess_passes: Number of majority filter passes (1-4)
    
    Returns:
        Dictionary with success status and SVG content
    """
    
    try:
        # Create a temporary SVGGenerator instance for this conversion
        temp_generator = SVGGenerator()
        svg_content = await temp_generator._convert_to_svg(
            image_base64, 
            quality, 
            save_images=True, 
            image_prefix="converted",
            preprocess=preprocess,
            preprocess_colors=preprocess_colors,
            preprocess_window=preprocess_window,
            preprocess_passes=preprocess_passes
        )
        return {
            'success': True,
            'svg': svg_content,
            'size': len(svg_content)
        }
    except Exception as e:
        return {
            'success': False,
            'error': str(e),
            'svg': ''
        }

@mcp.tool()
def clean_svg_artifacts(svg_content: str) -> Dict[str, Any]:
    """Clean SVG content by removing common artifacts and optimizing structure.
    
    Args:
        svg_content: SVG content to clean
    
    Returns:
        Dictionary with cleaned SVG and stats
    """
    
    try:
        original_size = len(svg_content)
        cleaned = SVGCleaner.clean_svg_artifacts(svg_content)
        cleaned_size = len(cleaned)
        
        return {
            'success': True,
            'cleaned_svg': cleaned,
            'original_size': original_size,
            'cleaned_size': cleaned_size,
            'reduction_percent': round((1 - cleaned_size / original_size) * 100, 2) if original_size > 0 else 0
        }
    except Exception as e:
        return {
            'success': False,
            'error': str(e),
            'cleaned_svg': svg_content
        }

@mcp.tool()
def list_generation_options() -> Dict[str, Any]:
    """List all available options for SVG generation.
    
    Returns:
        Dictionary of available styles, color palettes, sizes, and quality options
    """
    
    return {
        'styles': ['modern', 'classic', 'minimalist', 'tech', 'creative', 'abstract'],
        'color_palettes': ['vibrant', 'monochrome', 'pastel', 'bold', 'neutral'],
        'sizes': ['1024x1024', '512x512', '256x256'],
        'vector_qualities': ['high', 'medium', 'fast'],
        'max_variants': 3,
        'preprocessing_options': {
            'preprocess_colors_range': '4-20',
            'preprocess_window_options': [3, 5, 7],
            'preprocess_passes_range': '1-4'
        }
    }

if __name__ == "__main__":
    mcp.run()