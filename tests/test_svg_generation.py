#!/usr/bin/env python3
"""
Test end-to-end SVG generation from text descriptions
Tests the complete OpenAI + VTracer + preprocessing pipeline
"""

import asyncio
import os
from svg_designer.svg_generator import SVGGenerator
from svg_designer.models import SVGGenerationRequest

async def test_svg_generation():
    """Test various SVG generation scenarios using OpenAI + VTracer"""
    
    # Check for OpenAI API key
    if not os.getenv('OPENAI_API_KEY'):
        print("❌ Error: OPENAI_API_KEY environment variable not set")
        print("Please set your OpenAI API key: export OPENAI_API_KEY='your-key-here'")
        return
    
    svg_generator = SVGGenerator()
    
    test_cases = [
        {
            "description": "a pelican riding a bicycle",
            "size": "1024x1024",
            "num_variants": 3,
            "vector_quality": "medium",
            "preprocess": True,
            "preprocess_colors": 10,
            "preprocess_window": 5,
            "preprocess_passes": 3
        },
        {
            "description": "elegant heart icon for a wellness app, simple and clean",
            "style": "minimalist", 
            "color_palette": "pastel",
            "size": "1024x1024",
            "num_variants": 1,
            "vector_quality": "medium",
            "preprocess": True,
            "preprocess_colors": 8,
            "preprocess_window": 3,
            "preprocess_passes": 2
        },
        {
            "description": "creative mountain logo with sun, outdoor adventure brand",
            "style": "creative",
            "color_palette": "bold",
            "size": "1024x1024", 
            "num_variants": 1,
            "vector_quality": "high",
            "preprocess": True,
            "preprocess_colors": 12,
            "preprocess_window": 7,
            "preprocess_passes": 2
        },
        {
            "description": "abstract geometric logo, circles and triangles, corporate identity",
            "style": "abstract",
            "color_palette": "neutral",
            "size": "1024x1024",
            "num_variants": 1,
            "vector_quality": "medium",
            "preprocess": True,
            "preprocess_colors": 6,
            "preprocess_window": 5,
            "preprocess_passes": 1
        },
        {
            "description": "classic book icon with elegant typography elements",
            "style": "classic",
            "color_palette": "monochrome", 
            "size": "1024x1024",
            "num_variants": 1,
            "vector_quality": "high",
            "preprocess": False  # Test without preprocessing
        }
    ]
    
    print("🎨 SVG Generation Test Suite")
    print("=" * 50)
    print("Testing end-to-end text-to-SVG generation with various styles and preprocessing options")
    print()
    
    for i, test_case in enumerate(test_cases, 1):
        print(f"📝 Test Case {i}: {test_case['description']}")
        style = test_case.get('style', 'default')
        color_palette = test_case.get('color_palette', 'default')
        preprocess = test_case.get('preprocess', True)
        print(f"   Style: {style} | Colors: {color_palette}")
        print(f"   Quality: {test_case['vector_quality']} | Size: {test_case['size']}")
        print(f"   Preprocessing: {'enabled' if preprocess else 'disabled'}")
        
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
                    preprocess_str = "_nopreprocess" if not preprocess else ""
                    filename = f"test_gen_{i}{style_str}{preprocess_str}_v{variant['variant']}.svg"
                    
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
    
    print("🎉 SVG Generation test completed!")
    print("Generated files demonstrate:")
    print("- Different styles and color palettes")
    print("- Various preprocessing settings")
    print("- Quality comparison with/without preprocessing")

if __name__ == "__main__":
    asyncio.run(test_svg_generation())