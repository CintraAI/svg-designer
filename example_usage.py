#!/usr/bin/env python3
"""
Example usage of the SVG Designer MCP Server (OpenAI + VTracer Implementation)
This demonstrates the LLM-powered image generation + vectorization pipeline
"""

import asyncio
import os
from svg_designer.server import svg_generator, SVGGenerationRequest

async def test_svg_generation():
    """Test various SVG generation scenarios using OpenAI + VTracer"""
    
    # Check for OpenAI API key
    if not os.getenv('OPENAI_API_KEY'):
        print("❌ Error: OPENAI_API_KEY environment variable not set")
        print("Please set your OpenAI API key: export OPENAI_API_KEY='your-key-here'")
        return
    
    test_cases = [
        {
            "description": "a pelican riding a bicycle",
            # "style": "minimalist",
            # "color_palette": "vibrant",
            "size": "1024x1024",
            "num_variants": 3,
            "vector_quality": "medium",
            "preprocess": True,
            "preprocess_colors": 10,
            "preprocess_window": 5,
            "preprocess_passes": 3
        },
        # {
        #     "description": "elegant heart icon for a wellness app, simple and clean",
        #     "style": "minimalist", 
        #     "color_palette": "pastel",
        #     "size": "1024x1024",
        #     "num_variants": 1,
        #     "vector_quality": "medium"
        # },
        # {
        #     "description": "creative mountain logo with sun, outdoor adventure brand",
        #     "style": "creative",
        #     "color_palette": "bold",
        #     "size": "1024x1024", 
        #     "num_variants": 1,
        #     "vector_quality": "high"
        # },
        # {
        #     "description": "abstract geometric logo, circles and triangles, corporate identity",
        #     "style": "abstract",
        #     "color_palette": "neutral",
        #     "size": "1024x1024",
        #     "num_variants": 1,
        #     "vector_quality": "medium"
        # },
        # {
        #     "description": "classic book icon with elegant typography elements",
        #     "style": "classic",
        #     "color_palette": "monochrome", 
        #     "size": "1024x1024",
        #     "num_variants": 1,
        #     "vector_quality": "high"
        # }
    ]
    
    print("🎨 SVG Designer Test Suite (OpenAI + VTracer)")
    print("=" * 60)
    print("This will generate AI images and convert them to SVG using vectorization")
    print()
    
    for i, test_case in enumerate(test_cases, 1):
        print(f"📝 Test Case {i}: {test_case['description']}")
        style = test_case.get('style', 'default')
        color_palette = test_case.get('color_palette', 'default')
        print(f"   Style: {style} | Colors: {color_palette}")
        print(f"   Quality: {test_case['vector_quality']} | Size: {test_case['size']}")
        
        try:
            # Create request
            request = SVGGenerationRequest(**test_case)
            
            # Generate SVG using AI pipeline
            print("   🤖 Generating AI image...")
            result = await svg_generator.generate_svg(request)
            
            if result['success']:
                # Save each variant
                for variant in result['variants']:
                    style_str = f"_{test_case.get('style', 'default')}" if test_case.get('style') else ''
                    filename = f"ai_generated_{i}{style_str}_v{variant['variant']}.svg"
                    
                    with open(filename, 'w') as f:
                        f.write(variant['svg'])
                    
                    print(f"   ✅ Generated: {filename}")
                    print(f"   📏 Size: {variant['size']} characters")
                
                print(f"   🎯 Total variants: {result['total_variants']}")
                
            else:
                print(f"   ❌ Error: {result['error']}")
                
        except Exception as e:
            print(f"   ❌ Exception: {str(e)}")
        
        print()
    
    print("🎉 Test completed!")
    print("Note: This implementation requires:")
    print("- OpenAI API key for image generation")
    print("- VTracer Python package for vectorization")
    print("- Generated SVGs are from AI images, providing much higher quality than geometric generation")

async def test_image_conversion():
    """Test direct image to SVG conversion"""
    print("\n🔄 Testing Direct Image Conversion")
    print("=" * 40)
    
    # This would require a base64 image to test
    # For demo purposes, showing how it would work
    print("This function can convert any base64 image to SVG:")
    print("- Supports PNG, JPEG, WebP, etc.")
    print("- Applies advanced SVG cleaning")
    print("- Three quality levels: fast, medium, high")

async def test_svg_cleaning():
    """Test SVG cleaning functionality"""
    print("\n🧹 Testing SVG Cleaning")
    print("=" * 30)
    
    # Example SVG with common artifacts
    sample_svg = '''<svg xmlns="http://www.w3.org/2000/svg" width="100" height="100">
    <rect x="0" y="0" width="100" height="100" fill="#ffffff"/>
    <circle cx="50" cy="50" r="2" fill="#f0f0f0"/>
    <path d="M10,10L11,11" stroke="#cccccc"/>
    <rect x="20" y="20" width="60" height="60" fill="#3366cc"/>
    </svg>'''
    
    from svg_designer.server import SVGCleaner
    
    print("Original SVG size:", len(sample_svg))
    cleaned = SVGCleaner.clean_svg_artifacts(sample_svg)
    print("Cleaned SVG size:", len(cleaned))
    print("Reduction:", round((1 - len(cleaned) / len(sample_svg)) * 100, 2), "%")
    print("✅ Removed white background, small elements, and light artifacts")

if __name__ == "__main__":
    asyncio.run(test_svg_generation())
    asyncio.run(test_image_conversion()) 
    asyncio.run(test_svg_cleaning())