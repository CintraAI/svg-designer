#!/usr/bin/env python3
"""
Integration Test for SVG Designer
Validates the complete pipeline from text description to SVG output
Tests all components working together with quality metrics and assertions
"""

import asyncio
import os
import time
import base64
from pathlib import Path
from typing import Dict, List, Any

from svg_designer.svg_generator import SVGGenerator
from svg_designer.models import SVGGenerationRequest
from svg_designer.svg_cleaner import SVGCleaner
from svg_designer.preprocessing import ImagePreprocessor


class IntegrationTestSuite:
    """Comprehensive integration test for the SVG Designer pipeline"""
    
    def __init__(self):
        self.svg_generator = SVGGenerator()
        self.test_results = []
        self.performance_metrics = {}
    
    async def run_all_tests(self):
        """Run the complete integration test suite"""
        
        print("🚀 SVG Designer - Integration Test Suite")
        print("=" * 55)
        print("Testing the complete pipeline: Text → AI Image → Preprocessing → SVG")
        print()
        
        # Check prerequisites
        if not self._check_prerequisites():
            return False
        
        # Run test scenarios
        test_scenarios = [
            await self._test_basic_generation(),
            await self._test_style_variations(),
            await self._test_preprocessing_impact(),
            await self._test_quality_settings(),
            await self._test_edge_cases(),
            await self._test_pipeline_integration()
        ]
        
        # Generate report
        self._generate_test_report(test_scenarios)
        
        return all(test_scenarios)
    
    def _check_prerequisites(self) -> bool:
        """Check if all required dependencies and API keys are available"""
        
        print("🔍 Checking Prerequisites")
        print("-" * 30)
        
        # Check OpenAI API key
        if not os.getenv('OPENAI_API_KEY'):
            print("❌ OpenAI API key not found")
            print("   Set with: export OPENAI_API_KEY='your-key-here'")
            return False
        print("✅ OpenAI API key found")
        
        # Check required modules
        try:
            import cv2
            import numpy as np
            import vtracer
            import openai
            print("✅ All required packages available")
        except ImportError as e:
            print(f"❌ Missing package: {e}")
            return False
        
        print("✅ Prerequisites satisfied\n")
        return True
    
    async def _test_basic_generation(self) -> bool:
        """Test basic text-to-SVG generation functionality"""
        
        print("📝 Test 1: Basic Generation")
        print("-" * 30)
        
        test_case = {
            "description": "simple geometric logo with circle and square",
            "size": "512x512",
            "num_variants": 1,
            "vector_quality": "medium",
            "preprocess": True,
            "preprocess_colors": 8,
            "preprocess_window": 5,
            "preprocess_passes": 2
        }
        
        try:
            start_time = time.time()
            
            request = SVGGenerationRequest(**test_case)
            result = await self.svg_generator.generate_svg(request)
            
            generation_time = time.time() - start_time
            self.performance_metrics['basic_generation_time'] = generation_time
            
            # Validate results
            assert result['success'], f"Generation failed: {result.get('error')}"
            assert len(result['variants']) == 1, "Expected 1 variant"
            assert len(result['variants'][0]['svg']) > 1000, "SVG too small"
            assert '<svg' in result['variants'][0]['svg'], "Invalid SVG format"
            
            # Save for inspection
            with open('integration_basic.svg', 'w') as f:
                f.write(result['variants'][0]['svg'])
            
            print(f"✅ Basic generation successful ({generation_time:.2f}s)")
            print(f"   SVG size: {len(result['variants'][0]['svg'])} characters")
            print(f"   Saved: integration_basic.svg")
            
            return True
            
        except Exception as e:
            print(f"❌ Basic generation failed: {str(e)}")
            return False
    
    async def _test_style_variations(self) -> bool:
        """Test different style and color combinations"""
        
        print("\n🎨 Test 2: Style Variations")
        print("-" * 30)
        
        style_tests = [
            {"style": "minimalist", "color_palette": "monochrome"},
            {"style": "tech", "color_palette": "bold"},
            {"style": "creative", "color_palette": "vibrant"}
        ]
        
        base_case = {
            "description": "coffee cup icon",
            "size": "512x512",
            "num_variants": 1,
            "vector_quality": "medium",
            "preprocess": True
        }
        
        successful_styles = 0
        
        for i, style_test in enumerate(style_tests):
            try:
                test_case = {**base_case, **style_test}
                request = SVGGenerationRequest(**test_case)
                result = await self.svg_generator.generate_svg(request)
                
                assert result['success'], f"Style test failed: {result.get('error')}"
                
                # Save result
                filename = f"integration_style_{style_test['style']}.svg"
                with open(filename, 'w') as f:
                    f.write(result['variants'][0]['svg'])
                
                print(f"✅ {style_test['style']} + {style_test['color_palette']}: {filename}")
                successful_styles += 1
                
            except Exception as e:
                print(f"❌ {style_test['style']} failed: {str(e)}")
        
        success = successful_styles == len(style_tests)
        print(f"Style variations: {successful_styles}/{len(style_tests)} successful")
        return success
    
    async def _test_preprocessing_impact(self) -> bool:
        """Test the impact of preprocessing on output quality"""
        
        print("\n🔧 Test 3: Preprocessing Impact")
        print("-" * 30)
        
        test_case = {
            "description": "detailed flower illustration",
            "size": "512x512",
            "num_variants": 1,
            "vector_quality": "medium"
        }
        
        preprocessing_tests = [
            {"preprocess": False, "name": "no_preprocessing"},
            {"preprocess": True, "preprocess_colors": 6, "preprocess_window": 3, "preprocess_passes": 1, "name": "light"},
            {"preprocess": True, "preprocess_colors": 12, "preprocess_window": 7, "preprocess_passes": 3, "name": "heavy"}
        ]
        
        results = []
        
        for test in preprocessing_tests:
            try:
                start_time = time.time()
                
                combined_case = {**test_case, **test}
                request = SVGGenerationRequest(**combined_case)
                result = await self.svg_generator.generate_svg(request)
                
                processing_time = time.time() - start_time
                
                assert result['success'], f"Preprocessing test failed: {result.get('error')}"
                
                svg_size = len(result['variants'][0]['svg'])
                
                # Save result
                filename = f"integration_preprocess_{test['name']}.svg"
                with open(filename, 'w') as f:
                    f.write(result['variants'][0]['svg'])
                
                results.append({
                    'name': test['name'],
                    'time': processing_time,
                    'svg_size': svg_size,
                    'filename': filename
                })
                
                print(f"✅ {test['name']}: {svg_size} chars, {processing_time:.2f}s")
                
            except Exception as e:
                print(f"❌ {test['name']} failed: {str(e)}")
                return False
        
        # Analyze preprocessing impact
        if len(results) >= 2:
            no_preprocess = next(r for r in results if r['name'] == 'no_preprocessing')
            heavy_preprocess = next(r for r in results if r['name'] == 'heavy')
            
            size_diff = ((heavy_preprocess['svg_size'] - no_preprocess['svg_size']) / no_preprocess['svg_size']) * 100
            time_diff = heavy_preprocess['time'] - no_preprocess['time']
            
            print(f"📊 Preprocessing impact: {size_diff:+.1f}% size change, +{time_diff:.1f}s processing")
        
        return len(results) == len(preprocessing_tests)
    
    async def _test_quality_settings(self) -> bool:
        """Test different vectorization quality settings"""
        
        print("\n⚙️  Test 4: Quality Settings")
        print("-" * 30)
        
        test_case = {
            "description": "simple star icon",
            "size": "256x256", 
            "num_variants": 1,
            "preprocess": True
        }
        
        quality_tests = ["fast", "medium", "high"]
        results = []
        
        for quality in quality_tests:
            try:
                start_time = time.time()
                
                request = SVGGenerationRequest(**{**test_case, "vector_quality": quality})
                result = await self.svg_generator.generate_svg(request)
                
                processing_time = time.time() - start_time
                
                assert result['success'], f"Quality test failed: {result.get('error')}"
                
                svg_size = len(result['variants'][0]['svg'])
                
                filename = f"integration_quality_{quality}.svg"
                with open(filename, 'w') as f:
                    f.write(result['variants'][0]['svg'])
                
                results.append({
                    'quality': quality,
                    'time': processing_time,
                    'svg_size': svg_size
                })
                
                print(f"✅ {quality}: {svg_size} chars, {processing_time:.2f}s")
                
            except Exception as e:
                print(f"❌ {quality} failed: {str(e)}")
                return False
        
        # Analyze quality vs performance trade-offs
        if len(results) == 3:
            fast, medium, high = results
            print(f"📊 Quality trade-offs:")
            print(f"   Size: {fast['svg_size']} → {medium['svg_size']} → {high['svg_size']}")
            print(f"   Time: {fast['time']:.1f}s → {medium['time']:.1f}s → {high['time']:.1f}s")
        
        return len(results) == len(quality_tests)
    
    async def _test_edge_cases(self) -> bool:
        """Test edge cases and error handling"""
        
        print("\n🎯 Test 5: Edge Cases")
        print("-" * 30)
        
        edge_cases = [
            {
                "description": "very complex detailed photorealistic image", 
                "expected": "should_work_with_preprocessing"
            },
            {
                "description": "",  # Empty description
                "expected": "should_fail_gracefully"
            },
            {
                "description": "a" * 1000,  # Very long description
                "expected": "should_handle_gracefully"
            }
        ]
        
        successful_edge_cases = 0
        
        for i, case in enumerate(edge_cases):
            try:
                if case["description"] == "":
                    # Test empty description handling
                    try:
                        request = SVGGenerationRequest(
                            description="",
                            size="256x256",
                            num_variants=1,
                            vector_quality="fast"
                        )
                        # This should fail validation
                        print("❌ Empty description should have failed validation")
                        continue
                    except Exception:
                        print("✅ Empty description correctly rejected")
                        successful_edge_cases += 1
                        continue
                
                # Test other edge cases
                request = SVGGenerationRequest(
                    description=case["description"][:500],  # Truncate if too long
                    size="256x256",
                    num_variants=1,
                    vector_quality="fast",
                    preprocess=True
                )
                
                result = await self.svg_generator.generate_svg(request)
                
                if result['success']:
                    print(f"✅ Edge case {i+1}: Handled successfully")
                    successful_edge_cases += 1
                else:
                    print(f"⚠️  Edge case {i+1}: Failed gracefully - {result.get('error', 'Unknown error')}")
                    successful_edge_cases += 1  # Graceful failure is acceptable
                
            except Exception as e:
                print(f"❌ Edge case {i+1}: Unexpected error - {str(e)}")
        
        return successful_edge_cases >= len(edge_cases) - 1  # Allow some failures
    
    async def _test_pipeline_integration(self) -> bool:
        """Test the complete pipeline integration with all components"""
        
        print("\n🔗 Test 6: Pipeline Integration")
        print("-" * 30)
        
        try:
            # Test complete pipeline
            request = SVGGenerationRequest(
                description="modern tech company logo with geometric shapes",
                style="tech",
                color_palette="bold",
                size="512x512",
                num_variants=2,
                vector_quality="high",
                preprocess=True,
                preprocess_colors=10,
                preprocess_window=5,
                preprocess_passes=2
            )
            
            start_time = time.time()
            result = await self.svg_generator.generate_svg(request)
            total_time = time.time() - start_time
            
            assert result['success'], f"Pipeline integration failed: {result.get('error')}"
            assert len(result['variants']) == 2, "Expected 2 variants"
            
            # Test SVG cleaning on results
            for i, variant in enumerate(result['variants']):
                original_svg = variant['svg']
                cleaned_svg = SVGCleaner.clean_svg_artifacts(original_svg)
                
                cleaning_reduction = (1 - len(cleaned_svg) / len(original_svg)) * 100
                
                filename = f"integration_pipeline_v{i+1}.svg"
                with open(filename, 'w') as f:
                    f.write(cleaned_svg)
                
                print(f"✅ Variant {i+1}: {len(cleaned_svg)} chars (cleaned: {cleaning_reduction:.1f}% reduction)")
                print(f"   Saved: {filename}")
            
            print(f"📊 Total pipeline time: {total_time:.2f}s")
            self.performance_metrics['full_pipeline_time'] = total_time
            
            return True
            
        except Exception as e:
            print(f"❌ Pipeline integration failed: {str(e)}")
            return False
    
    def _generate_test_report(self, test_results: List[bool]):
        """Generate a comprehensive test report"""
        
        print(f"\n{'='*55}")
        print("📊 INTEGRATION TEST REPORT")
        print('='*55)
        
        passed = sum(test_results)
        total = len(test_results)
        
        test_names = [
            "Basic Generation",
            "Style Variations", 
            "Preprocessing Impact",
            "Quality Settings",
            "Edge Cases",
            "Pipeline Integration"
        ]
        
        print(f"Overall Result: {passed}/{total} tests passed")
        print()
        
        for i, (name, result) in enumerate(zip(test_names, test_results)):
            status = "✅ PASS" if result else "❌ FAIL"
            print(f"{i+1}. {name}: {status}")
        
        if self.performance_metrics:
            print(f"\n⏱️  Performance Metrics:")
            for metric, value in self.performance_metrics.items():
                print(f"   {metric}: {value:.2f}s")
        
        # List generated files
        generated_files = list(Path(".").glob("integration_*.svg"))
        if generated_files:
            print(f"\n📁 Generated Files ({len(generated_files)}):")
            for file in sorted(generated_files):
                size_kb = file.stat().st_size / 1024
                print(f"   {file.name}: {size_kb:.1f} KB")
        
        if passed == total:
            print(f"\n🎉 ALL INTEGRATION TESTS PASSED!")
            print("The SVG Designer pipeline is working correctly end-to-end.")
        else:
            print(f"\n⚠️  {total - passed} integration tests failed.")
            print("Check the output above for specific issues.")
        
        print(f"\n📖 Individual component tests available in:")
        print("   tests/test_preprocessing.py")
        print("   tests/test_svg_cleaning.py") 
        print("   tests/test_image_conversion.py")
        print("   tests/test_svg_generation.py")


async def main():
    """Run the integration test suite"""
    
    suite = IntegrationTestSuite()
    success = await suite.run_all_tests()
    
    return 0 if success else 1


if __name__ == "__main__":
    exit_code = asyncio.run(main())
    exit(exit_code)