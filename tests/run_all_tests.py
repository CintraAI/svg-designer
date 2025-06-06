#!/usr/bin/env python3
"""
Master test runner for SVG Designer
Runs all component tests in sequence to validate the entire pipeline
"""

import asyncio
import os
import sys
import subprocess
from pathlib import Path

async def run_test_file(test_file: str, description: str):
    """Run a test file and capture results"""
    
    print(f"\n{'=' * 60}")
    print(f"🧪 {description}")
    print(f"📄 Running: {test_file}")
    print('=' * 60)
    
    try:
        # Run the test file
        result = subprocess.run([
            sys.executable, test_file
        ], capture_output=True, text=True, cwd=Path(__file__).parent)
        
        if result.returncode == 0:
            print(result.stdout)
            if result.stderr:
                print("⚠️  Warnings:")
                print(result.stderr)
            print(f"✅ {description} - PASSED")
        else:
            print("❌ STDOUT:")
            print(result.stdout)
            print("❌ STDERR:")
            print(result.stderr)
            print(f"❌ {description} - FAILED (exit code: {result.returncode})")
            return False
            
    except Exception as e:
        print(f"❌ {description} - ERROR: {str(e)}")
        return False
    
    return True

async def check_prerequisites():
    """Check if all prerequisites are available"""
    
    print("🔍 Checking Prerequisites")
    print("=" * 30)
    
    prerequisites = []
    
    # Check OpenAI API key
    if os.getenv('OPENAI_API_KEY'):
        print("✅ OpenAI API key found")
        prerequisites.append(True)
    else:
        print("❌ OpenAI API key not found")
        print("   Set with: export OPENAI_API_KEY='your-key-here'")
        prerequisites.append(False)
    
    # Check required packages
    required_packages = ['cv2', 'numpy', 'vtracer', 'openai', 'fastmcp']
    
    for package in required_packages:
        try:
            __import__(package)
            print(f"✅ {package} installed")
            prerequisites.append(True)
        except ImportError:
            print(f"❌ {package} not found")
            prerequisites.append(False)
    
    all_good = all(prerequisites)
    
    if all_good:
        print("\n🎉 All prerequisites satisfied!")
    else:
        print("\n⚠️  Some prerequisites missing. Tests may fail.")
        print("Run 'poetry install' to install dependencies.")
    
    return all_good

async def main():
    """Run all tests in order"""
    
    print("🚀 SVG Designer - Complete Test Suite")
    print("=" * 50)
    print("This will test all components of the SVG designer:")
    print("1. Preprocessing (noise reduction)")
    print("2. SVG Cleaning (artifact removal)")
    print("3. Image Conversion (PNG/JPEG → SVG)")
    print("4. End-to-End Generation (Text → SVG)")
    print()
    
    # Check prerequisites
    prereqs_ok = await check_prerequisites()
    
    # Define test order and descriptions
    test_sequence = [
        {
            "file": "test_preprocessing.py",
            "description": "Image Preprocessing Tests",
            "required": True
        },
        {
            "file": "test_svg_cleaning.py", 
            "description": "SVG Cleaning Tests",
            "required": True
        },
        {
            "file": "test_image_conversion.py",
            "description": "Image to SVG Conversion Tests",
            "required": prereqs_ok  # Requires all dependencies
        },
        {
            "file": "test_svg_generation.py",
            "description": "End-to-End SVG Generation Tests",
            "required": prereqs_ok  # Requires OpenAI API key
        }
    ]
    
    results = []
    skipped = []
    
    for test in test_sequence:
        if test["required"]:
            success = await run_test_file(test["file"], test["description"])
            results.append(success)
        else:
            print(f"\n⏭️  Skipping {test['description']} (missing prerequisites)")
            skipped.append(test["description"])
    
    # Summary
    print(f"\n{'=' * 60}")
    print("📊 TEST SUMMARY")
    print('=' * 60)
    
    passed = sum(results)
    total_run = len(results)
    
    print(f"✅ Passed: {passed}/{total_run}")
    if skipped:
        print(f"⏭️  Skipped: {len(skipped)}")
        for skip in skipped:
            print(f"   - {skip}")
    
    if passed == total_run and total_run > 0:
        print("\n🎉 ALL TESTS PASSED!")
        print("Your SVG Designer is working correctly.")
        
        # Show generated files
        print("\n📁 Generated test files:")
        test_files = [
            "*.svg", "*_processed.png", "*_original.png", 
            "test_*.png", "synthetic_*.png"
        ]
        
        for pattern in test_files:
            files = list(Path(".").glob(pattern))
            if files:
                print(f"   {pattern}: {len(files)} files")
    
    elif total_run == 0:
        print("\n⚠️  No tests could be run due to missing prerequisites")
        print("Please install dependencies and set API keys")
    
    else:
        print(f"\n❌ {total_run - passed} tests failed")
        print("Check the output above for specific error details")
    
    print(f"\n📖 Individual test files can be run separately:")
    for test in test_sequence:
        print(f"   python {test['file']}")

if __name__ == "__main__":
    asyncio.run(main())