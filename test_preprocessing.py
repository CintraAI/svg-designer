#!/usr/bin/env python3
"""
Test script to verify the new preprocessing functionality
"""

import asyncio
import base64
from pathlib import Path
from svg_designer.server import ImagePreprocessor

async def test_preprocessing():
    """Test the new preprocessing functionality with existing images"""
    
    print("🔧 Testing Image Preprocessing")
    print("=" * 40)
    
    # Look for existing images to test with
    test_images = list(Path(".").glob("*_original.png"))
    
    if not test_images:
        print("❌ No test images found (looking for *_original.png files)")
        print("Please run the main example script first to generate test images")
        return
    
    for image_path in test_images[:1]:  # Test with first image only
        print(f"📸 Testing with: {image_path.name}")
        
        try:
            # Read image
            with open(image_path, 'rb') as f:
                image_data = f.read()
            
            print(f"   Original image size: {len(image_data)} bytes")
            
            # Test preprocessing with different settings
            test_settings = [
                {"k": 8, "window": 3, "passes": 1, "name": "light"},
                {"k": 10, "window": 5, "passes": 2, "name": "medium"},
                {"k": 12, "window": 7, "passes": 3, "name": "heavy"}
            ]
            
            for settings in test_settings:
                print(f"   🔧 Testing {settings['name']} preprocessing...")
                
                try:
                    processed_data = ImagePreprocessor.preprocess_image(
                        image_data,
                        k=settings['k'],
                        window=settings['window'], 
                        passes=settings['passes']
                    )
                    
                    # Save processed image
                    output_name = f"{image_path.stem}_{settings['name']}_processed.png"
                    with open(output_name, 'wb') as f:
                        f.write(processed_data)
                    
                    reduction = (1 - len(processed_data) / len(image_data)) * 100
                    print(f"   ✅ {settings['name']}: {len(processed_data)} bytes ({reduction:.1f}% size change)")
                    print(f"      Saved: {output_name}")
                    
                except Exception as e:
                    print(f"   ❌ {settings['name']} failed: {str(e)}")
        
        except Exception as e:
            print(f"   ❌ Failed to process {image_path.name}: {str(e)}")
        
        print()
    
    print("✅ Preprocessing test completed!")
    print("\nNote: Compare the original and processed images to see the noise reduction effect.")
    print("The processed images should have:")
    print("- Reduced color palette (smoother gradients)")
    print("- Less noise and small artifacts")
    print("- Cleaner edges that should vectorize better")

if __name__ == "__main__":
    asyncio.run(test_preprocessing())