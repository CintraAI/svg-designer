#!/usr/bin/env python3
"""
Example usage of the SVG Designer MCP Server
Run this to test the SVG generation functionality
"""

import asyncio
from svg_designer.server import svg_generator, SVGGenerationRequest

async def test_svg_generation():
    """Test various SVG generation scenarios"""
    
    test_cases = [
        {
            "description": "modern tech company logo with blue gradient",
            "style": "tech",
            "primary_color": "#0066CC",
            "secondary_color": "#00AAFF",
            "size": 200,
            "include_text": True,
            "text_content": "TECH"
        },
        {
            "description": "minimalist heart icon for wellness app",
            "style": "minimalist",
            "primary_color": "#FF6B6B",
            "size": 150
        },
        {
            "description": "creative star logo with rainbow colors",
            "style": "creative",
            "primary_color": "#FF6B35",
            "secondary_color": "#7209B7",
            "size": 250
        },
        {
            "description": "classic diamond shape for jewelry brand",
            "style": "classic",
            "primary_color": "#C0C0C0",
            "secondary_color": "#FFD700",
            "size": 180
        },
        {
            "description": "modern circular logo with tech elements",
            "style": "modern",
            "primary_color": "#6366F1",
            "secondary_color": "#8B5CF6",
            "size": 200
        }
    ]
    
    print("🎨 SVG Designer Test Suite")
    print("=" * 50)
    
    for i, test_case in enumerate(test_cases, 1):
        print(f"\n📝 Test Case {i}: {test_case['description']}")
        print(f"   Style: {test_case['style']}")
        print(f"   Colors: {test_case['primary_color']} → {test_case.get('secondary_color', 'auto')}")
        
        try:
            # Create request
            request = SVGGenerationRequest(**test_case)
            
            # Generate SVG
            svg_result = svg_generator.generate_svg(request)
            
            # Save to file
            filename = f"test_output_{i}_{test_case['style']}.svg"
            with open(filename, 'w') as f:
                f.write(svg_result)
            
            print(f"   ✅ Generated: {filename}")
            print(f"   📏 Size: {len(svg_result)} characters")
            
        except Exception as e:
            print(f"   ❌ Error: {str(e)}")
    
    print(f"\n🎉 Test completed! Check the generated .svg files")

if __name__ == "__main__":
    asyncio.run(test_svg_generation())