#!/usr/bin/env python3
import asyncio
import os
import tempfile
import subprocess
import re
import math
import base64
from typing import Dict, List, Optional, Any
from pathlib import Path
import aiofiles

from fastmcp import FastMCP
from pydantic import BaseModel, Field
import openai
import vtracer
import cv2
import numpy as np

mcp = FastMCP("SVG Designer")

class SVGGenerationRequest(BaseModel):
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

class ImagePreprocessor:
    """Preprocessor to reduce noise and improve vectorization quality"""
    
    @staticmethod
    def majority_filter(labels: np.ndarray, k: int, window: int) -> np.ndarray:
        """Return new labels after majority vote in window×window neighbourhood."""
        h, w = labels.shape
        win = window
        # pre-allocate array to hold summed counts for each class
        counts = np.zeros((k, h, w), dtype=np.float32)
        for c in range(k):
            mask = (labels == c).astype(np.float32)
            counts[c] = cv2.boxFilter(mask, ddepth=-1, ksize=(win, win), normalize=False, borderType=cv2.BORDER_REPLICATE)
        # argmax along class axis
        new_labels = np.argmax(counts, axis=0).astype(np.int32)
        return new_labels

    @staticmethod
    def majority_colour(img_bgr: np.ndarray, k: int = 10, window: int = 5, passes: int = 2) -> tuple[np.ndarray, np.ndarray]:
        """Apply k-means color reduction followed by majority filtering to reduce noise"""
        h, w = img_bgr.shape[:2]
        # k-means palette
        data = img_bgr.reshape(-1, 3).astype(np.float32)
        crit = (cv2.TERM_CRITERIA_EPS + cv2.TERM_CRITERIA_MAX_ITER, 50, 0.2)
        _, labels, centers = cv2.kmeans(data, k, None, crit, 3, cv2.KMEANS_PP_CENTERS)
        labels = labels.reshape(h, w)
        centers = centers.astype(np.uint8)
        # majority filter passes
        for _ in range(passes):
            labels = ImagePreprocessor.majority_filter(labels, k, window)
        # rebuild image
        out = centers[labels]
        return out, centers
    
    @staticmethod
    def preprocess_image(image_data: bytes, k: int = 10, window: int = 5, passes: int = 2) -> bytes:
        """Preprocess image to reduce noise before vectorization"""
        try:
            # Decode image
            nparr = np.frombuffer(image_data, np.uint8)
            img_bgr = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
            
            if img_bgr is None:
                raise Exception("Failed to decode image")
            
            # Apply majority color filtering
            clean_bgr, _ = ImagePreprocessor.majority_colour(img_bgr, k=k, window=window, passes=passes)
            
            # Encode back to PNG
            success, encoded_img = cv2.imencode('.png', clean_bgr)
            if not success:
                raise Exception("Failed to encode processed image")
                
            return encoded_img.tobytes()
            
        except Exception as e:
            raise Exception(f"Image preprocessing failed: {str(e)}")

class SVGCleaner:
    """Utility class to clean SVG artifacts and improve quality"""
    
    @staticmethod
    def clean_svg_artifacts(svg_content: str) -> str:
        """Remove unwanted artifacts from vectorized SVG"""
        cleaned_svg = svg_content
        
        # Remove elements with problematic colors (likely artifacts)
        unwanted_color_patterns = [
            # White/light colored elements that are likely background artifacts
            r'<(path|rect|polygon|circle|ellipse)[^>]*fill\s*=\s*["\']?\s*(#ffffff|white|#fff)\s*["\']?[^>]*>',
            r'<(path|rect|polygon|circle|ellipse)[^>]*stroke\s*=\s*["\']?\s*(#ffffff|white|#fff)\s*["\']?[^>]*>',
            # Very light gray artifacts
            r'<(path|rect|polygon|circle|ellipse)[^>]*fill\s*=\s*["\']?\s*#[c-f][c-f][c-f][c-f][c-f][c-f]\s*["\']?[^>]*>',
            r'<(path|rect|polygon|circle|ellipse)[^>]*stroke\s*=\s*["\']?\s*#[c-f][c-f][c-f][c-f][c-f][c-f]\s*["\']?[^>]*>',
        ]
        
        for pattern in unwanted_color_patterns:
            cleaned_svg = re.sub(pattern, '', cleaned_svg, flags=re.IGNORECASE)
        
        # Remove gray artifacts based on RGB similarity
        gray_pattern = r'<(path|rect|polygon|circle|ellipse)[^>]*(?:fill|stroke)\s*=\s*["\']?\s*#([0-9a-f]{6})\s*["\']?[^>]*>'
        
        def is_light_gray(match):
            element, color = match.groups()
            try:
                r = int(color[0:2], 16)
                g = int(color[2:4], 16) 
                b = int(color[4:6], 16)
                
                # Check if it's grayish (RGB values are similar)
                is_gray = abs(r - g) <= 10 and abs(g - b) <= 10 and abs(r - b) <= 10
                # Check if it's light (high RGB values)
                is_light = r > 180 and g > 180 and b > 180
                
                return is_gray and is_light
            except:
                return False
        
        cleaned_svg = re.sub(gray_pattern, lambda m: '' if is_light_gray(m) else m.group(0), cleaned_svg, flags=re.IGNORECASE)
        
        # Remove edge elements (likely artifacts at image borders)
        edge_patterns = [
            r'<(path|rect|polygon|circle|ellipse)[^>]*(?:x|cx)\s*=\s*["\']?0(?:\.0+)?["\']?[^>]*>',
            r'<(path|rect|polygon|circle|ellipse)[^>]*(?:y|cy)\s*=\s*["\']?0(?:\.0+)?["\']?[^>]*>',
        ]
        
        for pattern in edge_patterns:
            cleaned_svg = re.sub(pattern, '', cleaned_svg, flags=re.IGNORECASE)
        
        # Remove paths with minimal data (likely artifacts)
        cleaned_svg = re.sub(r'<path[^>]*d\s*=\s*["\'][MmLlHhVvCcSsQqTtAaZz\s,.-]{0,10}["\'][^>]*>', '', cleaned_svg, flags=re.IGNORECASE)
        
        # Remove small elements that are likely artifacts
        cleaned_svg = SVGCleaner._remove_small_elements(cleaned_svg)
        
        # Clean up whitespace
        cleaned_svg = re.sub(r'\s+', ' ', cleaned_svg)
        cleaned_svg = re.sub(r'>\s+<', '><', cleaned_svg)
        
        return cleaned_svg
    
    @staticmethod
    def _remove_small_elements(svg_content: str) -> str:
        """Remove small elements that are likely artifacts"""
        
        # Remove small rectangles
        def filter_rect(match):
            attrs = match.group(1)
            width_match = re.search(r'width\s*=\s*["\']?([\d.]+)', attrs, re.IGNORECASE)
            height_match = re.search(r'height\s*=\s*["\']?([\d.]+)', attrs, re.IGNORECASE)
            
            if width_match and height_match:
                width = float(width_match.group(1))
                height = float(height_match.group(1))
                if width * height < 100:  # Remove small rects
                    return ''
            return match.group(0)
        
        svg_content = re.sub(r'<rect([^>]*)>', filter_rect, svg_content, flags=re.IGNORECASE)
        
        # Remove small circles
        def filter_circle(match):
            attrs = match.group(1)
            r_match = re.search(r'r\s*=\s*["\']?([\d.]+)', attrs, re.IGNORECASE)
            
            if r_match:
                r = float(r_match.group(1))
                if math.pi * r * r < 100:  # Remove small circles
                    return ''
            return match.group(0)
        
        svg_content = re.sub(r'<circle([^>]*)>', filter_circle, svg_content, flags=re.IGNORECASE)
        
        # Remove small ellipses
        def filter_ellipse(match):
            attrs = match.group(1)
            rx_match = re.search(r'rx\s*=\s*["\']?([\d.]+)', attrs, re.IGNORECASE)
            ry_match = re.search(r'ry\s*=\s*["\']?([\d.]+)', attrs, re.IGNORECASE)
            
            if rx_match and ry_match:
                rx = float(rx_match.group(1))
                ry = float(ry_match.group(1))
                if math.pi * rx * ry < 100:  # Remove small ellipses
                    return ''
            return match.group(0)
        
        svg_content = re.sub(r'<ellipse([^>]*)>', filter_ellipse, svg_content, flags=re.IGNORECASE)
        
        # Remove short paths (likely artifacts)
        def filter_path(match):
            attrs = match.group(1)
            d_match = re.search(r'd\s*=\s*["\']([^"\']*)["\']', attrs, re.IGNORECASE)
            
            if d_match:
                d = d_match.group(1)
                if len(d) < 100:  # Remove paths with short d attribute
                    return ''
            return match.group(0)
        
        svg_content = re.sub(r'<path([^>]*)>', filter_path, svg_content, flags=re.IGNORECASE)
        
        return svg_content

class SVGGenerator:
    """Main SVG generation class using OpenAI + VTracer pipeline"""
    
    def __init__(self):
        self.client = openai.OpenAI(api_key=os.getenv('OPENAI_API_KEY'))
        self.cleaner = SVGCleaner()
    
    async def generate_svg(self, request: SVGGenerationRequest) -> Dict[str, Any]:
        """Generate SVG from text description using LLM + vectorization pipeline"""
        
        try:
            # Step 1: Generate optimized prompt for vector-friendly images
            system_prompt = self._create_system_prompt(request.style, request.color_palette)
            full_prompt = f"{system_prompt}\n\n{request.description}"
            
            # Step 2: Generate images using OpenAI
            images = await self._generate_images(full_prompt, request)
            
            # Step 3: Convert best image to SVG
            svg_results = []
            for i, image_data in enumerate(images):
                try:
                    image_prefix = f"variant_{i + 1}"
                    svg_content = await self._convert_to_svg(
                        image_data, 
                        request.vector_quality, 
                        save_images=True, 
                        image_prefix=image_prefix,
                        preprocess=request.preprocess,
                        preprocess_colors=request.preprocess_colors,
                        preprocess_window=request.preprocess_window,
                        preprocess_passes=request.preprocess_passes
                    )
                    svg_results.append({
                        'variant': i + 1,
                        'svg': svg_content,
                        'size': len(svg_content)
                    })
                except Exception as e:
                    print(f"Failed to convert variant {i + 1}: {str(e)}")
                    continue
            
            if not svg_results:
                raise Exception("Failed to convert any images to SVG")
            
            return {
                'success': True,
                'variants': svg_results,
                'total_variants': len(svg_results),
                'prompt_used': full_prompt
            }
            
        except Exception as e:
            return {
                'success': False,
                'error': str(e),
                'variants': []
            }
    
    def _create_system_prompt(self, style: Optional[str], color_palette: Optional[str]) -> str:
        """Create optimized system prompt for vector-friendly image generation"""
        
        base_prompt = """Create an extremely simple, vector-friendly illustration with the following characteristics:
- Clean, minimalist design with simple shapes and clear lines
- Limited color palette with solid colors (no gradients or textures)
- Geometric forms and abstract representations rather than detailed realism
- Suitable to be translated into scalable vector graphics (SVG) format
- Maintain visual clarity at different sizes
- Use negative space effectively
- Avoid complex details, textures, or photorealistic elements
- Avoid small elements that are likely to be artifacts in the SVG conversion process
- Avoid small borders or outlines on elements that might be hard to convert to SVG"""
        
        # Style-specific additions
        style_prompts = {
            "modern": "Use contemporary, sleek design elements with clean geometry and bold shapes",
            "classic": "Use timeless, traditional design elements with balanced proportions",
            "minimalist": "Use extreme simplicity with maximum white space and minimal elements",
            "tech": "Use angular, digital-inspired shapes with circuit-like patterns and modern tech aesthetics",
            "creative": "Use playful, artistic shapes with unique compositions and creative arrangements",
            "abstract": "Use non-representational geometric forms and artistic abstract compositions"
        }
        
        # Color palette additions
        color_prompts = {
            "vibrant": "Use bright, saturated colors that pop",
            "monochrome": "Use only black, white, and shades of gray",
            "pastel": "Use soft, muted pastel colors",
            "bold": "Use high-contrast, strong colors",
            "neutral": "Use earth tones and neutral colors"
        }
        
        prompt_parts = [base_prompt]
        
        if style and style in style_prompts:
            prompt_parts.append(f"- {style_prompts[style]}")
            
        if color_palette and color_palette in color_prompts:
            prompt_parts.append(f"- {color_prompts[color_palette]}")
        
        return "\n".join(prompt_parts) + "\n\nFor this specific request:"
    
    async def _generate_images(self, prompt: str, request: SVGGenerationRequest) -> List[str]:
        """Generate images using OpenAI API"""
        
        try:
            response = await asyncio.to_thread(
                self.client.images.generate,
                model='gpt-image-1',
                prompt=prompt,
                n=min(request.num_variants, 3),  # Request all variants at once, up to 3
                size=request.size,
            )
            
            if not response.data:
                raise Exception('No image data was generated')
            
            images = []
            for img in response.data:
                if not img.b64_json:
                    continue
                images.append(f"data:image/png;base64,{img.b64_json}")
            
            return images
            
        except Exception as e:
            raise Exception(f"Failed to generate images: {str(e)}")
    
    async def _convert_to_svg(self, image_data: str, quality: str, save_images: bool = False, image_prefix: str = "generated", preprocess: bool = True, preprocess_colors: int = 10, preprocess_window: int = 5, preprocess_passes: int = 2) -> str:
        """Convert base64 image to SVG using VTracer"""
        
        # Create temporary files
        with tempfile.TemporaryDirectory() as temp_dir:
            input_path = Path(temp_dir) / "input.png"
            output_path = Path(temp_dir) / "output.svg"
            
            try:
                # Decode base64 image
                header, encoded = image_data.split(',', 1)
                image_bytes = base64.b64decode(encoded)
                
                # Apply preprocessing if enabled
                if preprocess:
                    print(f"   🔧 Preprocessing image (k={preprocess_colors}, window={preprocess_window}, passes={preprocess_passes})")
                    try:
                        processed_bytes = ImagePreprocessor.preprocess_image(
                            image_bytes, 
                            k=preprocess_colors, 
                            window=preprocess_window, 
                            passes=preprocess_passes
                        )
                        print(f"   ✅ Preprocessing completed")
                        
                        # Save processed image for vectorization
                        async with aiofiles.open(input_path, 'wb') as f:
                            await f.write(processed_bytes)
                        
                        # Save both original and processed images for comparison if requested
                        if save_images:
                            original_save_path = f"{image_prefix}_original.png"
                            async with aiofiles.open(original_save_path, 'wb') as f:
                                await f.write(image_bytes)
                            print(f"   📸 Saved original image: {original_save_path}")
                            
                            processed_save_path = f"{image_prefix}_processed.png"
                            async with aiofiles.open(processed_save_path, 'wb') as f:
                                await f.write(processed_bytes)
                            print(f"   🔧 Saved processed image: {processed_save_path}")
                    
                    except Exception as e:
                        print(f"   ⚠️  Preprocessing failed ({str(e)}), using original image")
                        # Fall back to original image
                        async with aiofiles.open(input_path, 'wb') as f:
                            await f.write(image_bytes)
                        
                        if save_images:
                            original_save_path = f"{image_prefix}_original.png"
                            async with aiofiles.open(original_save_path, 'wb') as f:
                                await f.write(image_bytes)
                            print(f"   📸 Saved original image: {original_save_path}")
                else:
                    # Save input image without preprocessing
                    async with aiofiles.open(input_path, 'wb') as f:
                        await f.write(image_bytes)
                    
                    # Save original image for viewing if requested
                    if save_images:
                        original_save_path = f"{image_prefix}_original.png"
                        async with aiofiles.open(original_save_path, 'wb') as f:
                            await f.write(image_bytes)
                        print(f"   📸 Saved original image: {original_save_path}")
                
                # Convert to SVG using VTracer
                await self._vectorize_with_vtracer(input_path, output_path, quality)
                
                # Read and clean SVG
                async with aiofiles.open(output_path, 'r') as f:
                    svg_content = await f.read()
                
                # Clean artifacts
                cleaned_svg = self.cleaner.clean_svg_artifacts(svg_content)
                
                # Validate SVG
                if not cleaned_svg.strip() or '<svg' not in cleaned_svg:
                    raise Exception("Generated invalid SVG content")
                
                return cleaned_svg
                
            except Exception as e:
                raise Exception(f"Failed to convert image to SVG: {str(e)}")
    
    
    async def _vectorize_with_vtracer(self, input_path: Path, output_path: Path, quality: str) -> None:
        """Vectorize image using VTracer"""
        
        # Quality presets
        quality_settings = {
            "fast": {
                "filter_speckle": 2,
                "color_precision": 4,
                "layer_difference": 32,
                "corner_threshold": 80,
                "length_threshold": 8.0,
                "max_iterations": 5,
                "splice_threshold": 60,
                "path_precision": 2
            },
            "medium": {
                "filter_speckle": 4,
                "color_precision": 6,
                "layer_difference": 16,
                "corner_threshold": 60,
                "length_threshold": 4.0,
                "max_iterations": 10,
                "splice_threshold": 45,
                "path_precision": 3
            },
            "high": {
                "filter_speckle": 6,
                "color_precision": 8,
                "layer_difference": 8,
                "corner_threshold": 40,
                "length_threshold": 2.0,
                "max_iterations": 15,
                "splice_threshold": 30,
                "path_precision": 4
            }
        }
        
        settings = quality_settings.get(quality, quality_settings["medium"])
        
        def vectorize():
            vtracer.convert_image_to_svg_py(
                str(input_path),
                str(output_path),
                colormode='color',
                hierarchical='stacked',
                mode='spline',
                **settings
            )
        
        await asyncio.to_thread(vectorize)

# Initialize generator
svg_generator = SVGGenerator()

@mcp.tool()
async def generate_svg_from_description(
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
    
    if not os.getenv('OPENAI_API_KEY'):
        return {
            'success': False,
            'error': 'OpenAI API key not found. Please set OPENAI_API_KEY environment variable.',
            'variants': []
        }
    
    request = SVGGenerationRequest(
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
    
    return await svg_generator.generate_svg(request)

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
        svg_content = await svg_generator._convert_to_svg(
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
def list_generation_options() -> Dict[str, List[str]]:
    """List all available options for SVG generation.
    
    Returns:
        Dictionary of available styles, color palettes, sizes, and quality options
    """
    
    return {
        'styles': ['modern', 'classic', 'minimalist', 'tech', 'creative', 'abstract'],
        'color_palettes': ['vibrant', 'monochrome', 'pastel', 'bold', 'neutral'],
        'sizes': ['1024x1024', '512x512', '256x256'],
        'vector_qualities': ['high', 'medium', 'fast'],
        'max_variants': 3
    }

if __name__ == "__main__":
    mcp.run()