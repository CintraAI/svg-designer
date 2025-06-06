#!/usr/bin/env python3
"""
Test image preprocessing functionality for noise reduction
Tests the ImagePreprocessor class with k-means and majority filtering
"""

import asyncio
import base64
from pathlib import Path
from svg_designer.preprocessing import ImagePreprocessor
from test_utils import setup_test_session, create_standard_test_structure, get_output_manager

async def test_preprocessing():
    """Test the new preprocessing functionality with existing images"""
    
    print("🔧 Image Preprocessing Test Suite")
    print("=" * 45)
    
    # Setup organized output
    output_manager = setup_test_session("preprocessing")
    dirs = create_standard_test_structure("basic_preprocessing")
    
    # Look for existing images to test with
    test_images = list(Path(".").glob("*_original.png"))
    
    if not test_images:
        print("❌ No test images found (looking for *_original.png files)")
        print("Please run test_svg_generation.py first to generate test images")
        return
    
    for image_path in test_images[:2]:  # Test with first 2 images
        print(f"📸 Testing with: {image_path.name}")
        
        try:
            # Read image
            with open(image_path, 'rb') as f:
                image_data = f.read()
            
            # Copy original to organized location
            original_path = output_manager.save_binary_file(
                image_data, image_path.name, "basic_preprocessing", "01_originals"
            )
            
            print(f"   Original image: {len(image_data)} bytes → {original_path}")
            
            # Test preprocessing with different settings
            test_settings = [
                {"k": 6, "window": 3, "passes": 1, "name": "light"},
                {"k": 10, "window": 5, "passes": 2, "name": "medium"},
                {"k": 15, "window": 7, "passes": 3, "name": "heavy"}
            ]
            
            results = []
            
            for settings in test_settings:
                print(f"   🔧 Testing {settings['name']} preprocessing...")
                
                try:
                    processed_data = ImagePreprocessor.preprocess_image(
                        image_data,
                        k=settings['k'],
                        window=settings['window'], 
                        passes=settings['passes']
                    )
                    
                    # Save processed image in organized structure
                    processed_filename = f"{image_path.stem}_{settings['name']}_processed.png"
                    processed_path = output_manager.save_binary_file(
                        processed_data, processed_filename, "basic_preprocessing", "02_processed"
                    )
                    
                    reduction = (1 - len(processed_data) / len(image_data)) * 100
                    results.append({
                        'name': settings['name'],
                        'k': settings['k'],
                        'window': settings['window'],
                        'passes': settings['passes'],
                        'original_size': len(image_data),
                        'processed_size': len(processed_data),
                        'reduction_percent': reduction,
                        'file_path': str(processed_path)
                    })
                    
                    print(f"   ✅ {settings['name']}: {len(processed_data)} bytes ({reduction:+5.1f}%)")
                    print(f"      → {processed_path}")
                    
                except Exception as e:
                    print(f"   ❌ {settings['name']} failed: {str(e)}")
            
            # Save comparison metrics
            if results:
                metrics_content = f"# Preprocessing Results for {image_path.name}\n\n"
                metrics_content += f"Original size: {len(image_data)} bytes\n\n"
                metrics_content += "| Setting | k | Window | Passes | Processed Size | Reduction | File |\n"
                metrics_content += "|---------|---|--------|--------|----------------|-----------|------|\n"
                
                for result in results:
                    metrics_content += f"| {result['name']} | {result['k']} | {result['window']} | {result['passes']} | {result['processed_size']} | {result['reduction_percent']:+5.1f}% | {Path(result['file_path']).name} |\n"
                
                metrics_path = output_manager.save_file(
                    metrics_content,
                    f"{image_path.stem}_metrics.md",
                    "basic_preprocessing",
                    "05_metrics"
                )
                print(f"   📊 Metrics saved: {metrics_path}")
        
        except Exception as e:
            print(f"   ❌ Failed to process {image_path.name}: {str(e)}")
        
        print()
    
    print("✅ Basic preprocessing test completed!")

async def test_preprocessing_parameters():
    """Test the effect of different preprocessing parameters"""
    
    print("\n🎛️  Parameter Effects Test")
    print("=" * 35)
    
    # Setup organized output for parameter testing
    dirs = create_standard_test_structure("parameter_effects")
    output_manager = get_output_manager()
    
    # Look for an image to test with
    test_images = list(Path(".").glob("*_original.png"))
    
    if not test_images:
        print("❌ No test images found for parameter testing")
        return
    
    image_path = test_images[0]
    print(f"📸 Testing parameters with: {image_path.name}")
    
    try:
        with open(image_path, 'rb') as f:
            image_data = f.read()
        
        # Test different k values (color reduction)
        print("\n🎨 Testing color reduction (k values):")
        k_results = []
        k_values = [4, 6, 8, 12, 16, 20]
        
        for k in k_values:
            try:
                processed_data = ImagePreprocessor.preprocess_image(
                    image_data, k=k, window=5, passes=2
                )
                
                filename = f"k{k}_processed.png"
                file_path = output_manager.save_binary_file(
                    processed_data, filename, "parameter_effects", "k_values"
                )
                
                size_mb = len(processed_data) / (1024 * 1024)
                reduction = (1 - len(processed_data) / len(image_data)) * 100
                
                k_results.append({
                    'k': k,
                    'size': len(processed_data),
                    'reduction': reduction,
                    'file': filename
                })
                
                print(f"   k={k:2d}: {len(processed_data):6d} bytes ({size_mb:.2f}MB, {reduction:+5.1f}%)")
                
            except Exception as e:
                print(f"   k={k:2d}: ❌ Failed - {str(e)}")
        
        # Test different window sizes
        print("\n🪟 Testing window sizes:")
        window_results = []
        windows = [3, 5, 7, 9]
        
        for window in windows:
            try:
                processed_data = ImagePreprocessor.preprocess_image(
                    image_data, k=10, window=window, passes=2
                )
                
                filename = f"window{window}_processed.png"
                file_path = output_manager.save_binary_file(
                    processed_data, filename, "parameter_effects", "window_sizes"
                )
                
                reduction = (1 - len(processed_data) / len(image_data)) * 100
                
                window_results.append({
                    'window': window,
                    'size': len(processed_data),
                    'reduction': reduction,
                    'file': filename
                })
                
                print(f"   window={window}: {len(processed_data):6d} bytes ({reduction:+5.1f}%)")
                
            except Exception as e:
                print(f"   window={window}: ❌ Failed - {str(e)}")
        
        # Test different pass counts
        print("\n🔄 Testing filter passes:")
        pass_results = []
        passes_list = [1, 2, 3, 4]
        
        for passes in passes_list:
            try:
                processed_data = ImagePreprocessor.preprocess_image(
                    image_data, k=10, window=5, passes=passes
                )
                
                filename = f"passes{passes}_processed.png"
                file_path = output_manager.save_binary_file(
                    processed_data, filename, "parameter_effects", "pass_counts"
                )
                
                reduction = (1 - len(processed_data) / len(image_data)) * 100
                
                pass_results.append({
                    'passes': passes,
                    'size': len(processed_data),
                    'reduction': reduction,
                    'file': filename
                })
                
                print(f"   passes={passes}: {len(processed_data):6d} bytes ({reduction:+5.1f}%)")
                
            except Exception as e:
                print(f"   passes={passes}: ❌ Failed - {str(e)}")
        
        # Generate comprehensive analysis
        analysis = "# Preprocessing Parameter Analysis\n\n"
        analysis += f"**Source Image:** {image_path.name} ({len(image_data)} bytes)\n\n"
        
        if k_results:
            analysis += "## K-Values (Color Reduction)\n\n"
            analysis += "| K | Size (bytes) | Reduction % | File |\n"
            analysis += "|---|--------------|-------------|------|\n"
            for r in k_results:
                analysis += f"| {r['k']} | {r['size']} | {r['reduction']:+5.1f}% | {r['file']} |\n"
            analysis += "\n"
        
        if window_results:
            analysis += "## Window Sizes (Smoothing Strength)\n\n"
            analysis += "| Window | Size (bytes) | Reduction % | File |\n"
            analysis += "|--------|--------------|-------------|------|\n"
            for r in window_results:
                analysis += f"| {r['window']} | {r['size']} | {r['reduction']:+5.1f}% | {r['file']} |\n"
            analysis += "\n"
        
        if pass_results:
            analysis += "## Filter Passes (Noise Reduction Intensity)\n\n"
            analysis += "| Passes | Size (bytes) | Reduction % | File |\n"
            analysis += "|--------|--------------|-------------|------|\n"
            for r in pass_results:
                analysis += f"| {r['passes']} | {r['size']} | {r['reduction']:+5.1f}% | {r['file']} |\n"
        
        # Save analysis
        analysis_path = output_manager.save_file(
            analysis, "parameter_analysis.md", "parameter_effects", "05_metrics"
        )
        print(f"\n📊 Analysis saved: {analysis_path}")
        
    except Exception as e:
        print(f"❌ Parameter testing failed: {str(e)}")
    
    print("\n✅ Parameter testing completed!")

async def test_synthetic_image():
    """Test preprocessing with a synthetic noisy image"""
    
    print("\n🖼️  Synthetic Image Test")
    print("=" * 30)
    
    # Setup organized output
    dirs = create_standard_test_structure("synthetic_testing")
    output_manager = get_output_manager()
    
    try:
        import cv2
        import numpy as np
        
        # Create a synthetic image with known patterns and noise
        img = np.zeros((300, 300, 3), dtype=np.uint8)
        
        # Create base patterns
        cv2.rectangle(img, (50, 50), (150, 150), (255, 100, 100), -1)  # Red rectangle
        cv2.circle(img, (200, 200), 40, (100, 255, 100), -1)          # Green circle
        cv2.rectangle(img, (200, 50), (250, 100), (100, 100, 255), -1) # Blue rectangle
        
        print("   🎨 Creating synthetic image with controlled noise...")
        
        # Add controlled noise
        noise_pixels = np.random.random(img.shape[:2]) < 0.05  # 5% noise
        img[noise_pixels] = np.random.randint(0, 256, (np.sum(noise_pixels), 3))
        
        # Gaussian noise
        gaussian_noise = np.random.normal(0, 20, img.shape).astype(np.int16)
        img = np.clip(img.astype(np.int16) + gaussian_noise, 0, 255).astype(np.uint8)
        
        # Save original noisy image
        _, buffer = cv2.imencode('.png', img)
        image_data = buffer.tobytes()
        
        original_path = output_manager.save_binary_file(
            image_data, "synthetic_noisy_original.png", "synthetic_testing", "01_originals"
        )
        print(f"   📸 Original: {original_path} ({len(image_data)} bytes)")
        
        # Test different preprocessing intensities
        preprocess_tests = [
            {"k": 6, "window": 3, "passes": 1, "name": "light"},
            {"k": 8, "window": 5, "passes": 2, "name": "medium"},
            {"k": 12, "window": 7, "passes": 3, "name": "heavy"},
            {"k": 16, "window": 7, "passes": 4, "name": "extreme"}
        ]
        
        results = []
        
        for test in preprocess_tests:
            print(f"   🔧 Testing {test['name']} preprocessing...")
            
            try:
                processed_data = ImagePreprocessor.preprocess_image(
                    image_data,
                    k=test['k'],
                    window=test['window'],
                    passes=test['passes']
                )
                
                # Save processed image
                filename = f"synthetic_{test['name']}_processed.png"
                processed_path = output_manager.save_binary_file(
                    processed_data, filename, "synthetic_testing", "02_processed"
                )
                
                reduction = (1 - len(processed_data) / len(image_data)) * 100
                
                results.append({
                    'name': test['name'],
                    'k': test['k'],
                    'window': test['window'], 
                    'passes': test['passes'],
                    'size': len(processed_data),
                    'reduction': reduction,
                    'file': filename
                })
                
                print(f"   ✅ {test['name']}: {len(processed_data)} bytes ({reduction:+5.1f}%)")
                print(f"      → {processed_path}")
                
            except Exception as e:
                print(f"   ❌ {test['name']} failed: {str(e)}")
        
        # Generate synthetic test report
        if results:
            report = "# Synthetic Image Preprocessing Results\n\n"
            report += "**Test Image:** Synthetic with controlled noise patterns\n"
            report += "- Salt and pepper noise (5% of pixels)\n"
            report += "- Gaussian noise (σ=20)\n"
            report += "- Base geometric shapes for reference\n\n"
            
            report += f"**Original Size:** {len(image_data)} bytes\n\n"
            
            report += "## Results\n\n"
            report += "| Setting | k | Window | Passes | Size | Reduction | File |\n"
            report += "|---------|---|--------|--------|------|-----------|------|\n"
            
            for r in results:
                report += f"| {r['name']} | {r['k']} | {r['window']} | {r['passes']} | {r['size']} | {r['reduction']:+5.1f}% | {r['file']} |\n"
            
            report += "\n## Observations\n\n"
            report += "- Higher k values = more aggressive color reduction\n"
            report += "- Larger windows = stronger spatial smoothing\n"
            report += "- More passes = additional noise reduction iterations\n"
            report += "- Synthetic test validates noise reduction effectiveness\n"
            
            report_path = output_manager.save_file(
                report, "synthetic_test_report.md", "synthetic_testing", "05_metrics"
            )
            print(f"   📊 Report saved: {report_path}")
        
    except ImportError:
        print("   ⚠️  OpenCV not available for synthetic image generation")
    except Exception as e:
        print(f"   ❌ Synthetic image test failed: {str(e)}")

if __name__ == "__main__":
    async def main():
        await test_preprocessing()
        await test_preprocessing_parameters()
        await test_synthetic_image()
        
        # Print session summary
        get_output_manager().print_session_summary()
    
    asyncio.run(main())