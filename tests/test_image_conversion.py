#!/usr/bin/env python3
"""
Test direct image to SVG conversion
Tests the vectorization pipeline without AI generation
"""

import asyncio
import base64
from pathlib import Path
from svg_designer.svg_generator import SVGGenerator
from test_utils import setup_test_session, create_standard_test_structure, get_output_manager

async def test_image_conversion():
    """Test direct image to SVG conversion with existing images"""
    
    print("🔄 Image to SVG Conversion Test Suite")
    print("=" * 45)
    print("Testing direct conversion of PNG/JPEG images to SVG")
    print()
    
    # Setup organized output
    output_manager = setup_test_session("image_conversion")
    dirs = create_standard_test_structure("direct_conversion")
    
    svg_generator = SVGGenerator()
    
    # Look for existing images to test with
    test_images = list(Path(".").glob("*_original.png"))
    
    if not test_images:
        print("❌ No test images found (looking for *_original.png files)")
        print("Please run test_svg_generation.py first to generate test images")
        return
    
    # Test settings for comparison
    test_settings = [
        {
            "quality": "fast",
            "preprocess": False,
            "name": "fast_no_preprocess",
            "description": "Fast vectorization without preprocessing"
        },
        {
            "quality": "medium", 
            "preprocess": True,
            "preprocess_colors": 8,
            "preprocess_window": 3,
            "preprocess_passes": 2,
            "name": "medium_light_preprocess",
            "description": "Medium quality with light preprocessing"
        },
        {
            "quality": "high",
            "preprocess": True,
            "preprocess_colors": 12,
            "preprocess_window": 5,
            "preprocess_passes": 3,
            "name": "high_heavy_preprocess",
            "description": "High quality with heavy preprocessing"
        }
    ]
    
    conversion_results = []
    
    for image_path in test_images[:2]:  # Test with first 2 images only
        print(f"📸 Testing with: {image_path.name}")
        
        try:
            # Read and encode image
            with open(image_path, 'rb') as f:
                image_data = f.read()
            
            # Copy original to organized location
            original_path = output_manager.save_binary_file(
                image_data, image_path.name, "direct_conversion", "01_originals"
            )
            
            # Convert to base64 with data URI prefix
            encoded = base64.b64encode(image_data).decode('utf-8')
            image_base64 = f"data:image/png;base64,{encoded}"
            
            print(f"   Original: {len(image_data)} bytes → {original_path}")
            
            image_results = []
            
            for settings in test_settings:
                print(f"   🔧 Testing {settings['name']}...")
                
                try:
                    svg_content = await svg_generator._convert_to_svg(
                        image_base64,
                        quality=settings['quality'],
                        save_images=True,
                        image_prefix=f"{image_path.stem}_{settings['name']}",
                        preprocess=settings['preprocess'],
                        preprocess_colors=settings.get('preprocess_colors', 10),
                        preprocess_window=settings.get('preprocess_window', 5),
                        preprocess_passes=settings.get('preprocess_passes', 2)
                    )
                    
                    # Save SVG in organized structure
                    svg_filename = f"{image_path.stem}_{settings['name']}.svg"
                    svg_path = output_manager.save_file(
                        svg_content, svg_filename, "direct_conversion", "03_svgs"
                    )
                    
                    # Calculate metrics
                    svg_size = len(svg_content)
                    compression_ratio = len(image_data) / svg_size if svg_size > 0 else 0
                    
                    result = {
                        'image_name': image_path.name,
                        'setting_name': settings['name'],
                        'description': settings['description'],
                        'quality': settings['quality'],
                        'preprocess': settings['preprocess'],
                        'original_size': len(image_data),
                        'svg_size': svg_size,
                        'compression_ratio': compression_ratio,
                        'svg_file': svg_filename
                    }
                    
                    image_results.append(result)
                    conversion_results.append(result)
                    
                    print(f"   ✅ {settings['name']}: {svg_size:,} chars (ratio: {compression_ratio:.1f}x)")
                    print(f"      → {svg_path}")
                    
                except Exception as e:
                    print(f"   ❌ {settings['name']} failed: {str(e)}")
                    error_result = {
                        'image_name': image_path.name,
                        'setting_name': settings['name'],
                        'description': settings['description'],
                        'error': str(e)
                    }
                    conversion_results.append(error_result)
            
            # Generate comparison report for this image
            if image_results:
                comparison_content = f"""# Conversion Comparison: {image_path.name}

## Source Image
- **File:** {image_path.name}
- **Size:** {len(image_data):,} bytes ({len(image_data)/1024:.1f} KB)

## Conversion Results

| Setting | Quality | Preprocessing | SVG Size | Compression Ratio | File |
|---------|---------|---------------|----------|-------------------|------|
"""
                
                for result in image_results:
                    preprocess_str = "Yes" if result['preprocess'] else "No"
                    comparison_content += f"| {result['setting_name']} | {result['quality']} | {preprocess_str} | {result['svg_size']:,} | {result['compression_ratio']:.1f}x | {result['svg_file']} |\n"
                
                comparison_content += f"""

## Analysis

### Quality vs Speed Trade-offs
- **Fast + No Preprocessing:** Fastest conversion, larger SVG files
- **Medium + Light Preprocessing:** Balanced quality and speed
- **High + Heavy Preprocessing:** Best quality, slower conversion

### Preprocessing Impact
Preprocessing reduces noise and creates smoother vector paths:
- Reduces color complexity through k-means clustering
- Applies spatial filtering to remove small artifacts
- Results in cleaner, more scalable SVG output

### File Size Considerations
- SVG files are typically smaller than original PNG for simple graphics
- Complex images may result in larger SVG files
- Higher quality settings produce more detailed paths

## Recommendations
1. **Fast mode:** For rapid prototyping or batch processing
2. **Medium mode:** Best balance for most use cases
3. **High mode:** For final production graphics requiring maximum quality
"""
                
                comparison_path = output_manager.save_file(
                    comparison_content,
                    f"{image_path.stem}_conversion_comparison.md",
                    "direct_conversion",
                    "04_comparisons"
                )
                print(f"   📊 Comparison report: {comparison_path}")
        
        except Exception as e:
            print(f"   ❌ Failed to process {image_path.name}: {str(e)}")
        
        print()
    
    # Generate overall summary
    if conversion_results:
        successful_results = [r for r in conversion_results if 'error' not in r]
        
        summary_content = f"""# Image to SVG Conversion Test Summary

## Overview
Tests direct conversion of raster images to SVG format using different quality settings and preprocessing options.

## Test Results
Total conversions attempted: {len(conversion_results)}
Successful conversions: {len(successful_results)}

## Conversion Settings Comparison

| Setting | Description | Average SVG Size | Average Compression |
|---------|-------------|------------------|-------------------|
"""
        
        # Calculate averages by setting
        settings_summary = {}
        for result in successful_results:
            setting = result['setting_name']
            if setting not in settings_summary:
                settings_summary[setting] = {
                    'description': result['description'],
                    'svg_sizes': [],
                    'compression_ratios': []
                }
            settings_summary[setting]['svg_sizes'].append(result['svg_size'])
            settings_summary[setting]['compression_ratios'].append(result['compression_ratio'])
        
        for setting, data in settings_summary.items():
            avg_size = sum(data['svg_sizes']) // len(data['svg_sizes'])
            avg_compression = sum(data['compression_ratios']) / len(data['compression_ratios'])
            summary_content += f"| {setting} | {data['description']} | {avg_size:,} chars | {avg_compression:.1f}x |\n"
        
        summary_content += f"""

## Detailed Results

| Image | Setting | Quality | Preprocessing | Original Size | SVG Size | Ratio | Status |
|-------|---------|---------|---------------|---------------|----------|-------|--------|
"""
        
        for result in conversion_results:
            if 'error' in result:
                summary_content += f"| {result['image_name']} | {result['setting_name']} | - | - | - | - | - | ❌ Error |\n"
            else:
                preprocess_str = "Yes" if result['preprocess'] else "No"
                summary_content += f"| {result['image_name']} | {result['setting_name']} | {result['quality']} | {preprocess_str} | {result['original_size']:,} | {result['svg_size']:,} | {result['compression_ratio']:.1f}x | ✅ Success |\n"
        
        summary_content += f"""

## Key Findings

### Quality Impact
- **Fast mode:** Produces functional SVGs with basic detail preservation
- **Medium mode:** Good balance of quality and processing time
- **High mode:** Maximum detail preservation with longer processing time

### Preprocessing Benefits
1. **Noise Reduction:** Removes vectorization artifacts
2. **Color Simplification:** Reduces palette complexity
3. **Smoother Paths:** Creates more scalable vector graphics
4. **File Optimization:** Often results in smaller, cleaner SVG files

### Performance Characteristics
- Processing time increases with quality level
- Preprocessing adds computational overhead but improves output
- Memory usage scales with image size and quality settings

## Recommendations

### For Production Use
- Use **medium quality** with **light preprocessing** for general purposes
- Use **high quality** with **heavy preprocessing** for final graphics
- Use **fast mode** for batch processing or previews

### File Size Optimization
- Preprocessing often reduces final SVG size
- Higher quality may increase detail but improves scalability
- Consider post-processing with SVG optimizers for web use

## Generated Files
- **Originals:** Source PNG/JPEG files
- **SVGs:** Converted vector graphics in multiple quality levels
- **Comparisons:** Individual image analysis reports
- **Metrics:** This comprehensive summary
"""
        
        summary_path = output_manager.save_file(
            summary_content, "conversion_summary.md", "direct_conversion", "05_metrics"
        )
        
        print(f"📊 Conversion summary: {summary_path}")
    
    print("✅ Image conversion test completed!")

async def test_conversion_with_sample_image():
    """Test conversion with a simple generated sample"""
    print("\n🖼️  Sample Image Conversion Test")
    print("=" * 40)
    
    # Setup organized output for sample testing
    dirs = create_standard_test_structure("sample_conversion")
    output_manager = get_output_manager()
    
    try:
        import cv2
        import numpy as np
        
        print("   🎨 Creating synthetic test image...")
        
        # Create a simple test image programmatically
        img = np.zeros((200, 200, 3), dtype=np.uint8)
        img.fill(255)  # White background
        
        # Draw some geometric shapes
        cv2.rectangle(img, (50, 50), (150, 150), (255, 0, 0), -1)  # Blue rectangle
        cv2.circle(img, (100, 100), 30, (0, 255, 0), -1)  # Green circle
        cv2.polygon(img, np.array([[75, 75], [125, 75], [100, 125]]), (0, 0, 255), -1)  # Red triangle
        
        # Add some controlled noise
        noise = np.random.randint(0, 30, img.shape, dtype=np.uint8)
        img = cv2.add(img, noise)
        
        # Save synthetic image
        _, buffer = cv2.imencode('.png', img)
        image_data = buffer.tobytes()
        
        original_path = output_manager.save_binary_file(
            image_data, "synthetic_geometric_test.png", "sample_conversion", "01_originals"
        )
        
        print(f"   📸 Synthetic image: {original_path} ({len(image_data)} bytes)")
        
        # Convert to base64
        encoded = base64.b64encode(image_data).decode('utf-8')
        image_base64 = f"data:image/png;base64,{encoded}"
        
        svg_generator = SVGGenerator()
        
        # Test with and without preprocessing for comparison
        test_configs = [
            {
                "name": "no_preprocessing",
                "description": "Direct conversion without preprocessing",
                "preprocess": False,
                "quality": "medium"
            },
            {
                "name": "with_preprocessing", 
                "description": "Conversion with noise reduction preprocessing",
                "preprocess": True,
                "preprocess_colors": 6,
                "preprocess_window": 3,
                "preprocess_passes": 2,
                "quality": "medium"
            }
        ]
        
        sample_results = []
        
        for config in test_configs:
            print(f"   🔧 Testing {config['name']}...")
            
            try:
                svg_content = await svg_generator._convert_to_svg(
                    image_base64,
                    quality=config['quality'],
                    save_images=True,
                    image_prefix=f"synthetic_{config['name']}",
                    preprocess=config['preprocess'],
                    preprocess_colors=config.get('preprocess_colors', 10),
                    preprocess_window=config.get('preprocess_window', 5),
                    preprocess_passes=config.get('preprocess_passes', 2)
                )
                
                # Save SVG
                svg_filename = f"synthetic_{config['name']}.svg"
                svg_path = output_manager.save_file(
                    svg_content, svg_filename, "sample_conversion", "03_svgs"
                )
                
                sample_results.append({
                    'name': config['name'],
                    'description': config['description'],
                    'svg_size': len(svg_content),
                    'svg_file': svg_filename
                })
                
                print(f"   ✅ {config['name']}: {len(svg_content):,} chars → {svg_path}")
                
            except Exception as e:
                print(f"   ❌ {config['name']} failed: {str(e)}")
        
        # Generate sample comparison report
        if len(sample_results) == 2:
            no_preprocess = sample_results[0]
            with_preprocess = sample_results[1]
            
            size_diff = with_preprocess['svg_size'] - no_preprocess['svg_size']
            size_change_percent = (size_diff / no_preprocess['svg_size']) * 100
            
            sample_report = f"""# Synthetic Image Conversion Comparison

## Test Image
- **Type:** Synthetic geometric shapes with controlled noise
- **Content:** Rectangle, circle, triangle with random noise overlay
- **Size:** {len(image_data)} bytes
- **Dimensions:** 200x200 pixels

## Conversion Results

| Configuration | Description | SVG Size | File |
|---------------|-------------|----------|------|
| {no_preprocess['name']} | {no_preprocess['description']} | {no_preprocess['svg_size']:,} | {no_preprocess['svg_file']} |
| {with_preprocess['name']} | {with_preprocess['description']} | {with_preprocess['svg_size']:,} | {with_preprocess['svg_file']} |

## Analysis

### Size Impact
- **Without preprocessing:** {no_preprocess['svg_size']:,} characters
- **With preprocessing:** {with_preprocess['svg_size']:,} characters  
- **Difference:** {size_diff:+,} characters ({size_change_percent:+.1f}%)

### Quality Observations
- Preprocessing typically results in smoother vector paths
- Noise reduction leads to cleaner geometric shapes
- Color simplification reduces path complexity
- Better scalability at different zoom levels

### Recommendations
For synthetic or simple geometric images:
- Preprocessing provides clear quality benefits
- Slight size changes are typical and acceptable
- Focus on visual quality over file size for production graphics

## Visual Comparison
Compare the generated SVG files to see the difference in path smoothness and overall quality.
"""
            
            sample_report_path = output_manager.save_file(
                sample_report, "synthetic_comparison.md", "sample_conversion", "04_comparisons"
            )
            
            print(f"   📊 Sample analysis: {sample_report_path}")
            print(f"   📏 Size change: {size_diff:+,} chars ({size_change_percent:+.1f}%)")
        
    except ImportError:
        print("   ⚠️  OpenCV not available for sample image generation")
        print("   Install opencv-python to run synthetic image tests")
    except Exception as e:
        print(f"   ❌ Sample generation failed: {str(e)}")

if __name__ == "__main__":
    async def main():
        await test_image_conversion()
        await test_conversion_with_sample_image()
        
        # Print session summary
        get_output_manager().print_session_summary()
    
    asyncio.run(main())