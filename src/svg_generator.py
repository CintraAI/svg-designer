"""
SVG generation using OpenAI + VTracer pipeline
"""

import asyncio
import os
import tempfile
import base64
from typing import Dict, List, Optional, Any, cast, Literal
from pathlib import Path
import aiofiles

import openai
import vtracer

from .models import SVGGenerationRequest
from .preprocessing import ImagePreprocessor
from .svg_cleaner import SVGCleaner


class SVGGenerator:
    """Main SVG generation class using OpenAI + VTracer pipeline"""
    
    def __init__(self, api_key: Optional[str] = None):
        self.api_key = api_key
        self.client = None
        self.cleaner = SVGCleaner()
    
    def _get_client(self, api_key: str):
        """Get or create OpenAI client with the provided API key"""
        if self.client is None or self.api_key != api_key:
            self.api_key = api_key
            self.client = openai.OpenAI(api_key=api_key)
        return self.client
    
    async def generate_svg(self, request: SVGGenerationRequest, output_dir: Optional[Path] = None) -> Dict[str, Any]:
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
                        preprocess_passes=request.preprocess_passes,
                        output_dir=output_dir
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
            client = self._get_client(request.api_key)
            
            # Cast size to the correct literal type for OpenAI API
            size_literal = cast(Literal['1024x1024', '1536x1024', '1024x1536', '256x256', '512x512', '1792x1024', '1024x1792'], request.size)
            
            response = await asyncio.to_thread(
                client.images.generate,
                model='gpt-image-1',
                prompt=prompt,
                n=min(request.num_variants, 3),  # Request all variants at once, up to 3
                size=size_literal,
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
    
    async def _convert_to_svg(self, image_data: str, quality: str, save_images: bool = False, image_prefix: str = "generated", preprocess: bool = True, preprocess_colors: int = 10, preprocess_window: int = 5, preprocess_passes: int = 2, output_dir: Optional[Path] = None) -> str:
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
                        if save_images and output_dir:
                            # Create originals and processed subdirectories
                            originals_dir = output_dir / "01_originals"
                            processed_dir = output_dir / "02_processed"
                            originals_dir.mkdir(parents=True, exist_ok=True)
                            processed_dir.mkdir(parents=True, exist_ok=True)
                            
                            original_save_path = originals_dir / f"{image_prefix}_original.png"
                            async with aiofiles.open(original_save_path, 'wb') as f:
                                await f.write(image_bytes)
                            print(f"   📸 Saved original image: {original_save_path}")
                            
                            processed_save_path = processed_dir / f"{image_prefix}_processed.png"
                            async with aiofiles.open(processed_save_path, 'wb') as f:
                                await f.write(processed_bytes)
                            print(f"   🔧 Saved processed image: {processed_save_path}")
                    
                    except Exception as e:
                        print(f"   ⚠️  Preprocessing failed ({str(e)}), using original image")
                        # Fall back to original image
                        async with aiofiles.open(input_path, 'wb') as f:
                            await f.write(image_bytes)
                        
                        if save_images and output_dir:
                            originals_dir = output_dir / "01_originals"
                            originals_dir.mkdir(parents=True, exist_ok=True)
                            original_save_path = originals_dir / f"{image_prefix}_original.png"
                            async with aiofiles.open(original_save_path, 'wb') as f:
                                await f.write(image_bytes)
                            print(f"   📸 Saved original image: {original_save_path}")
                else:
                    # Save input image without preprocessing
                    async with aiofiles.open(input_path, 'wb') as f:
                        await f.write(image_bytes)
                    
                    # Save original image for viewing if requested
                    if save_images and output_dir:
                        originals_dir = output_dir / "01_originals"
                        originals_dir.mkdir(parents=True, exist_ok=True)
                        original_save_path = originals_dir / f"{image_prefix}_original.png"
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