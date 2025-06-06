#!/usr/bin/env python3
"""
SVG Designer - Example Usage
Simple demonstration of how to use the SVG Designer components
"""

import asyncio
import os
from svg_designer.svg_generator import SVGGenerator
from svg_designer.models import SVGGenerationRequest
from svg_designer.svg_cleaner import SVGCleaner

async def example_basic_generation():
    """Basic example of generating an SVG from text"""
    
    print("🎨 SVG Designer - Basic Example")
    print("=" * 40)
    
    # Check for API key
    if not os.getenv('OPENAI_API_KEY'):
        print("❌ Please set OPENAI_API_KEY environment variable")
        print("   export OPENAI_API_KEY='your-key-here'")
        return
    
    # Create generator
    generator = SVGGenerator()
    
    # Simple request
    request = SVGGenerationRequest(
        description="a simple coffee cup icon",
        style="minimalist",
        color_palette="monochrome",
        size="512x512",
        num_variants=1,
        vector_quality="medium",
        preprocess=True,
        preprocess_colors=8,
        preprocess_window=5,
        preprocess_passes=2
    )
    
    print(f"📝 Generating: {request.description}")
    print(f"   Style: {request.style}")
    print(f"   Colors: {request.color_palette}")
    print(f"   Preprocessing: enabled")
    
    # Generate SVG
    result = await generator.generate_svg(request)
    
    if result['success']:
        svg_content = result['variants'][0]['svg']
        
        # Save result
        filename = "example_coffee_cup.svg"
        with open(filename, 'w') as f:
            f.write(svg_content)
        
        print(f"✅ Generated: {filename}")
        print(f"   Size: {len(svg_content)} characters")
        print(f"   Prompt used: {result['prompt_used'][:100]}...")
        
        # Optional: Clean the SVG further
        cleaned_svg = SVGCleaner.clean_svg_artifacts(svg_content)
        if len(cleaned_svg) < len(svg_content):
            cleaned_filename = "example_coffee_cup_cleaned.svg"
            with open(cleaned_filename, 'w') as f:
                f.write(cleaned_svg)
            
            reduction = (1 - len(cleaned_svg) / len(svg_content)) * 100
            print(f"🧹 Cleaned version: {cleaned_filename} ({reduction:.1f}% smaller)")
        
    else:
        print(f"❌ Generation failed: {result['error']}")

async def example_style_comparison():
    """Example comparing different styles for the same subject"""
    
    print("\n🎭 Style Comparison Example")
    print("=" * 35)
    
    if not os.getenv('OPENAI_API_KEY'):
        print("❌ OpenAI API key required")
        return
    
    generator = SVGGenerator()
    
    # Test different styles
    styles = [
        {"style": "minimalist", "color_palette": "monochrome"},
        {"style": "tech", "color_palette": "bold"},
        {"style": "creative", "color_palette": "vibrant"}
    ]
    
    base_description = "mountain peak logo"
    
    for i, style_config in enumerate(styles, 1):
        print(f"\n🎨 Style {i}: {style_config['style']} + {style_config['color_palette']}")
        
        request = SVGGenerationRequest(
            description=base_description,
            size="256x256",  # Smaller for faster generation
            num_variants=1,
            vector_quality="fast",  # Faster for example
            preprocess=True,
            **style_config
        )
        
        result = await generator.generate_svg(request)
        
        if result['success']:
            filename = f"example_mountain_{style_config['style']}.svg"
            with open(filename, 'w') as f:
                f.write(result['variants'][0]['svg'])
            
            print(f"   ✅ Generated: {filename}")
            print(f"   Size: {len(result['variants'][0]['svg'])} characters")
        else:
            print(f"   ❌ Failed: {result['error']}")

def example_svg_cleaning():
    """Example of SVG cleaning without generation"""
    
    print("\n🧹 SVG Cleaning Example")
    print("=" * 30)
    
    # Sample SVG with artifacts
    sample_svg = '''<svg xmlns="http://www.w3.org/2000/svg" width="200" height="200">
    <rect x="0" y="0" width="200" height="200" fill="white"/>
    <circle cx="10" cy="10" r="2" fill="#f0f0f0"/>
    <rect x="50" y="50" width="100" height="100" fill="#3366cc"/>
    <circle cx="100" cy="100" r="30" fill="#ff6600"/>
    <path d="M5,5L6,6" stroke="#cccccc"/>
    <rect x="0" y="0" width="3" height="200" fill="#ddd"/>
    </svg>'''
    
    print(f"Original SVG: {len(sample_svg)} characters")
    
    # Clean the SVG
    cleaned_svg = SVGCleaner.clean_svg_artifacts(sample_svg)
    
    reduction = (1 - len(cleaned_svg) / len(sample_svg)) * 100
    print(f"Cleaned SVG:  {len(cleaned_svg)} characters ({reduction:.1f}% reduction)")
    
    # Save both versions
    with open("example_original.svg", 'w') as f:
        f.write(sample_svg)
    
    with open("example_cleaned.svg", 'w') as f:
        f.write(cleaned_svg)
    
    print("✅ Saved: example_original.svg and example_cleaned.svg")
    print("   Compare them to see the cleaning effect")

async def main():
    """Run all examples"""
    
    print("🚀 SVG Designer Examples")
    print("=" * 30)
    print("This demonstrates basic usage of the SVG Designer components")
    print()
    
    # Run examples
    await example_basic_generation()
    await example_style_comparison()
    example_svg_cleaning()
    
    print(f"\n🎉 Examples completed!")
    print("Generated files show different aspects of the SVG Designer:")
    print("- Basic text-to-SVG generation with preprocessing")
    print("- Style and color palette variations")
    print("- SVG cleaning and artifact removal")
    print()
    print("For comprehensive testing, run:")
    print("   python tests/integration_test.py")

if __name__ == "__main__":
    asyncio.run(main())