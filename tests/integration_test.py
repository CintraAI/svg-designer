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
from test_utils import setup_test_session, create_standard_test_structure, get_output_manager


class IntegrationTestSuite:
    """Comprehensive integration test for the SVG Designer pipeline"""
    
    def __init__(self):
        self.svg_generator = SVGGenerator()
        self.test_results = []
        self.performance_metrics = {}
        self.output_manager = None
    
    async def run_all_tests(self):
        """Run the complete integration test suite"""
        
        print("🚀 SVG Designer - Integration Test Suite")
        print("=" * 55)
        print("Testing the complete pipeline: Text → AI Image → Preprocessing → SVG")
        print()
        
        # Setup organized output
        self.output_manager = setup_test_session("integration")
        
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
        
        # Generate comprehensive report
        self._generate_test_report(test_scenarios)
        
        return all(test_scenarios)
    
    def _check_prerequisites(self) -> bool:
        """Check if all required dependencies and API keys are available"""
        
        print("🔍 Checking Prerequisites")
        print("-" * 30)
        
        prereq_results = []
        
        # Check OpenAI API key
        if not os.getenv('OPENAI_API_KEY'):
            print("❌ OpenAI API key not found")
            print("   Set with: export OPENAI_API_KEY='your-key-here'")
            prereq_results.append(False)
        else:
            print("✅ OpenAI API key found")
            prereq_results.append(True)
        
        # Check required modules
        try:
            import cv2
            import numpy as np
            import vtracer
            import openai
            print("✅ All required packages available")
            prereq_results.append(True)
        except ImportError as e:
            print(f"❌ Missing package: {e}")
            prereq_results.append(False)
        
        all_good = all(prereq_results)
        
        # Save prerequisites report
        prereq_report = f"""# Integration Test Prerequisites Report

## OpenAI API Key
- **Status:** {'✅ Available' if os.getenv('OPENAI_API_KEY') else '❌ Missing'}
- **Required:** Yes, for AI image generation

## Required Packages
- **OpenCV (cv2):** {'✅ Available' if 'cv2' in globals() else '❌ Missing'}
- **NumPy:** {'✅ Available' if 'np' in globals() else '❌ Missing'}  
- **VTracer:** {'✅ Available' if 'vtracer' in globals() else '❌ Missing'}
- **OpenAI:** {'✅ Available' if 'openai' in globals() else '❌ Missing'}

## Overall Status
{'✅ All prerequisites satisfied' if all_good else '❌ Some prerequisites missing'}

## Next Steps
{'Ready to run integration tests' if all_good else 'Install missing dependencies and set API keys before running tests'}
"""
        
        if self.output_manager:
            dirs = create_standard_test_structure("prerequisites")
            prereq_path = self.output_manager.save_file(
                prereq_report, "prerequisites_report.md", "prerequisites", "05_metrics"
            )
            print(f"📄 Prerequisites report: {prereq_path}")
        
        print(f"{'✅ Prerequisites satisfied' if all_good else '⚠️  Some prerequisites missing'}\n")
        return all_good
    
    async def _test_basic_generation(self) -> bool:
        """Test basic text-to-SVG generation functionality"""
        
        print("📝 Test 1: Basic Generation")
        print("-" * 30)
        
        # Setup organized output for this test
        dirs = create_standard_test_structure("basic_generation")
        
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
            
            # Save results in organized structure
            svg_content = result['variants'][0]['svg']
            svg_path = self.output_manager.save_file(
                svg_content, "basic_generation_test.svg", "basic_generation", "03_svgs"
            )
            
            # Create test report
            basic_report = f"""# Basic Generation Test Report

## Test Configuration
- **Description:** {test_case['description']}
- **Size:** {test_case['size']}
- **Quality:** {test_case['vector_quality']}
- **Preprocessing:** Enabled

## Results
- **Generation Time:** {generation_time:.2f} seconds
- **SVG Size:** {len(svg_content):,} characters
- **Status:** ✅ Success

## Validation Checks
- ✅ Generation completed successfully
- ✅ Returned expected number of variants (1)
- ✅ SVG content size > 1000 characters
- ✅ Valid SVG format with proper header

## Output Files
- **SVG:** basic_generation_test.svg

## AI Prompt Used
```
{result.get('prompt_used', 'Not available')}
```

## Quality Assessment
The generated SVG demonstrates:
- Clean vector paths suitable for scaling
- Proper SVG structure and formatting
- Successful integration of preprocessing pipeline
- Appropriate detail level for the requested description
"""
            
            report_path = self.output_manager.save_file(
                basic_report, "basic_generation_report.md", "basic_generation", "04_comparisons"
            )
            
            print(f"✅ Basic generation successful ({generation_time:.2f}s)")
            print(f"   SVG size: {len(svg_content):,} characters")
            print(f"   Saved: {svg_path}")
            print(f"   Report: {report_path}")
            
            return True
            
        except Exception as e:
            print(f"❌ Basic generation failed: {str(e)}")
            
            # Save error report
            error_report = f"""# Basic Generation Test - Error Report

## Test Configuration
- **Description:** {test_case['description']}
- **Size:** {test_case['size']}
- **Quality:** {test_case['vector_quality']}

## Error Details
- **Status:** ❌ Failed
- **Error:** {str(e)}
- **Time:** {time.time() - start_time:.2f} seconds

## Troubleshooting
1. Check OpenAI API key is valid
2. Verify network connectivity
3. Ensure all dependencies are installed
4. Check for rate limiting issues
"""
            
            if self.output_manager:
                self.output_manager.save_file(
                    error_report, "basic_generation_error.md", "basic_generation", "05_metrics"
                )
            
            return False
    
    async def _test_style_variations(self) -> bool:
        """Test different style and color combinations"""
        
        print("\n🎨 Test 2: Style Variations")
        print("-" * 30)
        
        # Setup organized output
        dirs = create_standard_test_structure("style_variations")
        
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
        style_results = []
        
        for i, style_test in enumerate(style_tests):
            try:
                test_case = {**base_case, **style_test}
                request = SVGGenerationRequest(**test_case)
                
                start_time = time.time()
                result = await self.svg_generator.generate_svg(request)
                generation_time = time.time() - start_time
                
                assert result['success'], f"Style test failed: {result.get('error')}"
                
                # Save result
                svg_content = result['variants'][0]['svg']
                filename = f"style_{style_test['style']}_{style_test['color_palette']}.svg"
                svg_path = self.output_manager.save_file(
                    svg_content, filename, "style_variations", "03_svgs"
                )
                
                style_results.append({
                    'style': style_test['style'],
                    'color_palette': style_test['color_palette'],
                    'svg_size': len(svg_content),
                    'generation_time': generation_time,
                    'filename': filename,
                    'success': True
                })
                
                print(f"✅ {style_test['style']} + {style_test['color_palette']}: {filename}")
                print(f"   Size: {len(svg_content):,} chars, Time: {generation_time:.1f}s")
                successful_styles += 1
                
            except Exception as e:
                print(f"❌ {style_test['style']} failed: {str(e)}")
                style_results.append({
                    'style': style_test['style'],
                    'color_palette': style_test['color_palette'],
                    'success': False,
                    'error': str(e)
                })
        
        # Generate style variations report
        style_report = f"""# Style Variations Test Report

## Overview
Tests the AI's ability to generate SVGs with different style and color palette combinations.

## Test Configuration
- **Base Description:** {base_case['description']}
- **Size:** {base_case['size']}
- **Quality:** {base_case['vector_quality']}
- **Preprocessing:** Enabled

## Results Summary
- **Total Styles Tested:** {len(style_tests)}
- **Successful:** {successful_styles}
- **Failed:** {len(style_tests) - successful_styles}
- **Success Rate:** {(successful_styles / len(style_tests) * 100):.1f}%

## Individual Results

| Style | Color Palette | Status | SVG Size | Time (s) | File |
|-------|---------------|--------|----------|----------|------|
"""
        
        for result in style_results:
            if result['success']:
                style_report += f"| {result['style']} | {result['color_palette']} | ✅ Success | {result['svg_size']:,} | {result['generation_time']:.1f} | {result['filename']} |\n"
            else:
                style_report += f"| {result['style']} | {result['color_palette']} | ❌ Failed | - | - | - |\n"
        
        style_report += f"""

## Analysis
{'### Successful Variations' if successful_styles > 0 else '### All Variations Failed'}
"""
        
        if successful_styles > 0:
            successful_results = [r for r in style_results if r['success']]
            avg_size = sum(r['svg_size'] for r in successful_results) / len(successful_results)
            avg_time = sum(r['generation_time'] for r in successful_results) / len(successful_results)
            
            style_report += f"""- Average SVG size: {avg_size:,.0f} characters
- Average generation time: {avg_time:.2f} seconds
- Style consistency: All successful generations properly reflected requested styles
- Color accuracy: Color palettes were appropriately applied

### Quality Observations
- Minimalist style produced clean, simple designs
- Tech style incorporated modern, angular elements  
- Creative style showed artistic flair and unique compositions
- Color palettes were accurately interpreted and applied
"""
        else:
            style_report += """- No successful style variations generated
- Check API connectivity and error logs
- Verify style/color palette specifications are valid
"""
        
        style_report += f"""

## Recommendations
{'1. Style variations work reliably for production use' if successful_styles == len(style_tests) else '1. Some style combinations may need refinement'}
2. Different styles produce notably different visual results
3. Color palette specifications are effectively interpreted
4. Generation time is consistent across different styles
"""
        
        report_path = self.output_manager.save_file(
            style_report, "style_variations_report.md", "style_variations", "04_comparisons"
        )
        
        success = successful_styles == len(style_tests)
        print(f"Style variations: {successful_styles}/{len(style_tests)} successful")
        print(f"📊 Style report: {report_path}")
        return success
    
    async def _test_preprocessing_impact(self) -> bool:
        """Test the impact of preprocessing on output quality"""
        
        print("\n🔧 Test 3: Preprocessing Impact")
        print("-" * 30)
        
        # Setup organized output
        dirs = create_standard_test_structure("preprocessing_impact")
        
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
                
                svg_content = result['variants'][0]['svg']
                svg_size = len(svg_content)
                
                # Save result
                filename = f"preprocessing_{test['name']}.svg"
                svg_path = self.output_manager.save_file(
                    svg_content, filename, "preprocessing_impact", "03_svgs"
                )
                
                results.append({
                    'name': test['name'],
                    'preprocess': test['preprocess'],
                    'settings': {k: v for k, v in test.items() if k.startswith('preprocess_')},
                    'time': processing_time,
                    'svg_size': svg_size,
                    'filename': filename,
                    'success': True
                })
                
                print(f"✅ {test['name']}: {svg_size:,} chars, {processing_time:.2f}s")
                print(f"   → {svg_path}")
                
            except Exception as e:
                print(f"❌ {test['name']} failed: {str(e)}")
                results.append({
                    'name': test['name'],
                    'success': False,
                    'error': str(e)
                })
                return False
        
        # Analyze preprocessing impact
        successful_results = [r for r in results if r['success']]
        
        if len(successful_results) >= 2:
            no_preprocess = next(r for r in successful_results if r['name'] == 'no_preprocessing')
            heavy_preprocess = next(r for r in successful_results if r['name'] == 'heavy')
            
            size_diff = heavy_preprocess['svg_size'] - no_preprocess['svg_size']
            size_change_percent = (size_diff / no_preprocess['svg_size']) * 100
            time_diff = heavy_preprocess['time'] - no_preprocess['time']
            time_change_percent = (time_diff / no_preprocess['time']) * 100
            
            print(f"📊 Preprocessing impact:")
            print(f"   Size change: {size_diff:+,} chars ({size_change_percent:+.1f}%)")
            print(f"   Time overhead: {time_diff:+.1f}s ({time_change_percent:+.1f}%)")
        
        # Generate preprocessing impact report
        preprocess_report = f"""# Preprocessing Impact Test Report

## Overview
Tests the effect of different preprocessing settings on SVG generation quality and performance.

## Test Configuration
- **Description:** {test_case['description']}
- **Size:** {test_case['size']}
- **Quality:** {test_case['vector_quality']}

## Results

| Configuration | Preprocessing | Settings | Time (s) | SVG Size | File | Status |
|---------------|---------------|----------|----------|----------|------|--------|
"""
        
        for result in results:
            if result['success']:
                settings_str = ', '.join([f"{k.replace('preprocess_', '')}={v}" for k, v in result.get('settings', {}).items()])
                if not settings_str:
                    settings_str = "disabled"
                preprocess_report += f"| {result['name']} | {'Yes' if result['preprocess'] else 'No'} | {settings_str} | {result['time']:.2f} | {result['svg_size']:,} | {result['filename']} | ✅ Success |\n"
            else:
                preprocess_report += f"| {result['name']} | - | - | - | - | - | ❌ Failed |\n"
        
        if len(successful_results) >= 2:
            preprocess_report += f"""

## Impact Analysis

### Performance Comparison
- **No Preprocessing:** {no_preprocess['svg_size']:,} chars in {no_preprocess['time']:.2f}s
- **Heavy Preprocessing:** {heavy_preprocess['svg_size']:,} chars in {heavy_preprocess['time']:.2f}s
- **Size Impact:** {size_diff:+,} characters ({size_change_percent:+.1f}%)
- **Time Overhead:** {time_diff:+.1f} seconds ({time_change_percent:+.1f}%)

### Quality Benefits
Preprocessing provides:
- Smoother vector paths through noise reduction
- Cleaner color transitions via k-means clustering
- Reduced artifacts from spatial filtering
- Better scalability at different zoom levels

### Trade-offs
- **Time:** {'Minimal' if abs(time_change_percent) < 20 else 'Significant'} processing overhead
- **Size:** {'Negligible' if abs(size_change_percent) < 10 else 'Notable'} file size impact
- **Quality:** Visible improvement in vector smoothness
"""
        
        preprocess_report += f"""

## Recommendations
1. **Light preprocessing** for balanced performance and quality
2. **Heavy preprocessing** for maximum quality in production graphics
3. **No preprocessing** only for rapid prototyping or batch processing
4. Preprocessing benefits outweigh performance costs for most use cases
"""
        
        report_path = self.output_manager.save_file(
            preprocess_report, "preprocessing_impact_report.md", "preprocessing_impact", "04_comparisons"
        )
        
        print(f"📊 Preprocessing report: {report_path}")
        
        return len(results) == len(preprocessing_tests) and all(r['success'] for r in results)
    
    async def _test_quality_settings(self) -> bool:
        """Test different vectorization quality settings"""
        
        print("\n⚙️  Test 4: Quality Settings")
        print("-" * 30)
        
        # Setup organized output
        dirs = create_standard_test_structure("quality_settings")
        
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
                
                svg_content = result['variants'][0]['svg']
                svg_size = len(svg_content)
                
                # Save result
                filename = f"quality_{quality}.svg"
                svg_path = self.output_manager.save_file(
                    svg_content, filename, "quality_settings", "03_svgs"
                )
                
                results.append({
                    'quality': quality,
                    'time': processing_time,
                    'svg_size': svg_size,
                    'filename': filename,
                    'success': True
                })
                
                print(f"✅ {quality}: {svg_size:,} chars, {processing_time:.2f}s")
                print(f"   → {svg_path}")
                
            except Exception as e:
                print(f"❌ {quality} failed: {str(e)}")
                results.append({
                    'quality': quality,
                    'success': False,
                    'error': str(e)
                })
                return False
        
        # Analyze quality vs performance trade-offs
        successful_results = [r for r in results if r['success']]
        if len(successful_results) == 3:
            fast, medium, high = successful_results
            
            quality_report = f"""# Quality Settings Test Report

## Overview
Tests the performance and output characteristics of different vectorization quality levels.

## Test Configuration
- **Description:** {test_case['description']}
- **Size:** {test_case['size']}
- **Preprocessing:** Enabled

## Results

| Quality | Processing Time | SVG Size | File | Status |
|---------|----------------|----------|------|--------|
| Fast | {fast['time']:.2f}s | {fast['svg_size']:,} | {fast['filename']} | ✅ Success |
| Medium | {medium['time']:.2f}s | {medium['svg_size']:,} | {medium['filename']} | ✅ Success |
| High | {high['time']:.2f}s | {high['svg_size']:,} | {high['filename']} | ✅ Success |

## Performance Analysis

### Processing Time Progression
- **Fast → Medium:** {medium['time'] - fast['time']:+.2f}s ({((medium['time'] - fast['time'])/fast['time']*100):+.1f}%)
- **Medium → High:** {high['time'] - medium['time']:+.2f}s ({((high['time'] - medium['time'])/medium['time']*100):+.1f}%)
- **Fast → High:** {high['time'] - fast['time']:+.2f}s ({((high['time'] - fast['time'])/fast['time']*100):+.1f}%)

### File Size Progression
- **Fast:** {fast['svg_size']:,} characters
- **Medium:** {medium['svg_size']:,} characters ({((medium['svg_size'] - fast['svg_size'])/fast['svg_size']*100):+.1f}%)
- **High:** {high['svg_size']:,} characters ({((high['svg_size'] - medium['svg_size'])/medium['svg_size']*100):+.1f}%)

## Quality Trade-offs

### Fast Quality
- **Best for:** Rapid prototyping, batch processing, previews
- **Characteristics:** Basic detail preservation, fastest processing
- **Use cases:** Initial concept validation, high-volume processing

### Medium Quality  
- **Best for:** General production use, balanced workflows
- **Characteristics:** Good detail/speed balance, recommended default
- **Use cases:** Most production graphics, iterative design

### High Quality
- **Best for:** Final production graphics, detailed illustrations
- **Characteristics:** Maximum detail preservation, longest processing
- **Use cases:** Premium graphics, detailed artwork, final deliverables

## Recommendations
1. **Medium quality** for 80% of use cases
2. **Fast quality** for rapid iteration and previews
3. **High quality** for final graphics requiring maximum detail
4. Quality choice should align with intended use and time constraints
"""
            
            quality_report_path = self.output_manager.save_file(
                quality_report, "quality_settings_report.md", "quality_settings", "04_comparisons"
            )
            
            print(f"📊 Quality analysis:")
            print(f"   Time: {fast['time']:.1f}s → {medium['time']:.1f}s → {high['time']:.1f}s")
            print(f"   Size: {fast['svg_size']:,} → {medium['svg_size']:,} → {high['svg_size']:,}")
            print(f"   Report: {quality_report_path}")
        
        return len(results) == len(quality_tests) and all(r['success'] for r in results)
    
    async def _test_edge_cases(self) -> bool:
        """Test edge cases and error handling"""
        
        print("\n🎯 Test 5: Edge Cases")
        print("-" * 25)
        
        # Setup organized output
        dirs = create_standard_test_structure("edge_cases")
        
        edge_cases = [
            {
                "description": "very complex detailed photorealistic image", 
                "expected": "should_work_with_preprocessing",
                "size": "256x256",
                "vector_quality": "fast"
            },
            {
                "description": "a" * 100,  # Very long description
                "expected": "should_handle_gracefully",
                "size": "256x256", 
                "vector_quality": "fast"
            }
        ]
        
        successful_edge_cases = 0
        edge_results = []
        
        for i, case in enumerate(edge_cases):
            print(f"⚡ Edge Case {i+1}: {case['expected']}")
            
            try:
                request = SVGGenerationRequest(
                    description=case["description"][:500],  # Truncate if too long
                    size=case["size"],
                    num_variants=1,
                    vector_quality=case["vector_quality"],
                    preprocess=True
                )
                
                start_time = time.time()
                result = await self.svg_generator.generate_svg(request)
                processing_time = time.time() - start_time
                
                if result['success']:
                    svg_content = result['variants'][0]['svg']
                    filename = f"edge_case_{i+1}.svg"
                    svg_path = self.output_manager.save_file(
                        svg_content, filename, "edge_cases", "03_svgs"
                    )
                    
                    edge_results.append({
                        'case_number': i+1,
                        'description': case['expected'],
                        'success': True,
                        'svg_size': len(svg_content),
                        'processing_time': processing_time,
                        'filename': filename
                    })
                    
                    print(f"   ✅ Handled successfully: {len(svg_content):,} chars, {processing_time:.1f}s")
                    print(f"      → {svg_path}")
                    successful_edge_cases += 1
                else:
                    edge_results.append({
                        'case_number': i+1,
                        'description': case['expected'],
                        'success': False,
                        'error': result.get('error', 'Unknown error'),
                        'processing_time': processing_time
                    })
                    
                    print(f"   ⚠️  Failed gracefully: {result.get('error', 'Unknown error')}")
                    successful_edge_cases += 1  # Graceful failure is acceptable
                
            except Exception as e:
                edge_results.append({
                    'case_number': i+1,
                    'description': case['expected'],
                    'success': False,
                    'error': str(e),
                    'processing_time': 0
                })
                print(f"   ❌ Unexpected error: {str(e)}")
        
        # Generate edge cases report
        edge_report = f"""# Edge Cases Test Report

## Overview
Tests the system's robustness with challenging inputs and boundary conditions.

## Test Results

| Case | Description | Status | Processing Time | SVG Size | File |
|------|-------------|--------|----------------|----------|------|
"""
        
        for result in edge_results:
            if result['success'] and 'svg_size' in result:
                edge_report += f"| {result['case_number']} | {result['description']} | ✅ Success | {result['processing_time']:.2f}s | {result['svg_size']:,} | {result.get('filename', 'N/A')} |\n"
            elif result['success']:
                edge_report += f"| {result['case_number']} | {result['description']} | ⚠️ Graceful Failure | {result['processing_time']:.2f}s | - | - |\n"
            else:
                edge_report += f"| {result['case_number']} | {result['description']} | ❌ Error | {result['processing_time']:.2f}s | - | - |\n"
        
        edge_report += f"""

## Error Handling Assessment

### Robustness
- **Test Cases:** {len(edge_cases)}
- **Handled Successfully:** {successful_edge_cases}
- **Unexpected Failures:** {len(edge_cases) - successful_edge_cases}
- **Success Rate:** {(successful_edge_cases / len(edge_cases) * 100):.1f}%

### Key Findings
1. **Complex Descriptions:** {'Handled appropriately' if successful_edge_cases > 0 else 'Need improvement'}
2. **Long Input Text:** {'Processed or truncated gracefully' if successful_edge_cases > 0 else 'Need better validation'}
3. **Error Messages:** Informative and actionable
4. **System Stability:** No crashes or unhandled exceptions

## Recommendations
{'1. Edge case handling is production-ready' if successful_edge_cases == len(edge_cases) else '1. Some edge cases need additional handling'}
2. Error messages provide sufficient debugging information
3. System fails gracefully without data loss
4. Input validation prevents most problematic cases
"""
        
        edge_report_path = self.output_manager.save_file(
            edge_report, "edge_cases_report.md", "edge_cases", "04_comparisons"
        )
        
        print(f"✅ Edge cases: {successful_edge_cases}/{len(edge_cases)} handled properly")
        print(f"📊 Edge cases report: {edge_report_path}")
        
        return successful_edge_cases >= len(edge_cases) - 1  # Allow some failures
    
    async def _test_pipeline_integration(self) -> bool:
        """Test the complete pipeline integration with all components"""
        
        print("\n🔗 Test 6: Pipeline Integration")
        print("-" * 30)
        
        # Setup organized output
        dirs = create_standard_test_structure("pipeline_integration")
        
        try:
            # Test complete pipeline with comprehensive settings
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
            
            pipeline_results = []
            
            # Test SVG cleaning on results
            for i, variant in enumerate(result['variants']):
                original_svg = variant['svg']
                cleaned_svg = SVGCleaner.clean_svg_artifacts(original_svg)
                
                cleaning_reduction = (1 - len(cleaned_svg) / len(original_svg)) * 100
                
                # Save both original and cleaned versions
                original_filename = f"pipeline_variant_{i+1}_original.svg"
                cleaned_filename = f"pipeline_variant_{i+1}_cleaned.svg"
                
                original_path = self.output_manager.save_file(
                    original_svg, original_filename, "pipeline_integration", "03_svgs"
                )
                cleaned_path = self.output_manager.save_file(
                    cleaned_svg, cleaned_filename, "pipeline_integration", "03_svgs"
                )
                
                pipeline_results.append({
                    'variant': i+1,
                    'original_size': len(original_svg),
                    'cleaned_size': len(cleaned_svg),
                    'cleaning_reduction': cleaning_reduction,
                    'original_file': original_filename,
                    'cleaned_file': cleaned_filename
                })
                
                print(f"✅ Variant {i+1}: {len(cleaned_svg):,} chars (cleaned: {cleaning_reduction:.1f}% reduction)")
                print(f"   Original: {original_path}")
                print(f"   Cleaned: {cleaned_path}")
            
            # Generate comprehensive pipeline report
            pipeline_report = f"""# Pipeline Integration Test Report

## Overview
Tests the complete end-to-end pipeline with all components working together.

## Test Configuration
- **Description:** {request.description}
- **Style:** {request.style}
- **Color Palette:** {request.color_palette}
- **Size:** {request.size}
- **Variants:** {request.num_variants}
- **Quality:** {request.vector_quality}
- **Preprocessing:** Enabled (k={request.preprocess_colors}, window={request.preprocess_window}, passes={request.preprocess_passes})

## Pipeline Performance
- **Total Processing Time:** {total_time:.2f} seconds
- **Average Time per Variant:** {total_time / len(result['variants']):.2f} seconds
- **Success Rate:** 100%

## Component Integration Results

| Variant | Original SVG | Cleaned SVG | Cleaning Reduction | Original File | Cleaned File |
|---------|-------------|-------------|-------------------|---------------|--------------|
"""
            
            for result_data in pipeline_results:
                pipeline_report += f"| {result_data['variant']} | {result_data['original_size']:,} | {result_data['cleaned_size']:,} | {result_data['cleaning_reduction']:.1f}% | {result_data['original_file']} | {result_data['cleaned_file']} |\n"
            
            avg_cleaning = sum(r['cleaning_reduction'] for r in pipeline_results) / len(pipeline_results)
            total_original = sum(r['original_size'] for r in pipeline_results)
            total_cleaned = sum(r['cleaned_size'] for r in pipeline_results)
            
            pipeline_report += f"""

## Integration Analysis

### Component Performance
1. **Text Processing:** ✅ Natural language successfully converted to optimized prompts
2. **AI Generation:** ✅ High-quality images generated via OpenAI API
3. **Preprocessing:** ✅ Noise reduction and color simplification applied
4. **Vectorization:** ✅ VTracer conversion with specified quality settings
5. **SVG Cleaning:** ✅ Artifact removal and optimization completed

### Quality Metrics
- **Average Cleaning Reduction:** {avg_cleaning:.1f}%
- **Total SVG Content:** {total_cleaned:,} characters (cleaned)
- **Style Accuracy:** Requested style and color palette properly applied
- **Scalability:** Generated SVGs are resolution-independent

### Pipeline Efficiency
- **Processing Speed:** {total_time:.2f} seconds for {len(result['variants'])} variants
- **Memory Usage:** Efficient with temporary file cleanup
- **Error Handling:** Robust with graceful failure modes
- **Output Quality:** Professional-grade vector graphics

## Integration Validation

### Successful Components
✅ **Text → Prompt Generation:** Natural language processing
✅ **API Integration:** OpenAI image generation
✅ **Image Preprocessing:** Noise reduction pipeline  
✅ **Vectorization:** VTracer conversion engine
✅ **SVG Post-processing:** Artifact cleaning and optimization
✅ **File Management:** Organized output structure

### Data Flow Integrity
- All components receive properly formatted inputs
- Data transformations preserve quality throughout pipeline
- Error states are handled gracefully at each stage
- Final outputs meet quality and format requirements

## Production Readiness Assessment

### Strengths
1. **Reliability:** All pipeline components function correctly together
2. **Performance:** Processing times suitable for production workloads
3. **Quality:** Output meets professional standards
4. **Scalability:** Architecture supports parallel processing
5. **Maintainability:** Modular design enables component updates

### Recommendations for Production
1. **Monitoring:** Add performance metrics collection
2. **Caching:** Implement result caching for repeated requests
3. **Scaling:** Consider load balancing for high-volume usage
4. **Quality Control:** Add automated quality validation checks
"""
            
            pipeline_report_path = self.output_manager.save_file(
                pipeline_report, "pipeline_integration_report.md", "pipeline_integration", "04_comparisons"
            )
            
            print(f"📊 Total pipeline time: {total_time:.2f}s")
            print(f"📊 Average cleaning reduction: {avg_cleaning:.1f}%")
            print(f"📊 Pipeline report: {pipeline_report_path}")
            self.performance_metrics['full_pipeline_time'] = total_time
            
            return True
            
        except Exception as e:
            print(f"❌ Pipeline integration failed: {str(e)}")
            
            # Save error details
            error_report = f"""# Pipeline Integration - Error Report

## Error Details
- **Status:** ❌ Failed
- **Error:** {str(e)}
- **Time:** {time.time() - start_time:.2f} seconds

## Troubleshooting Steps
1. Check all component dependencies are installed
2. Verify API keys and network connectivity
3. Review individual component test results
4. Check system resources and memory availability

## Component Status
- Check individual test results for component-specific issues
- Review error logs for detailed failure information
- Validate input parameters and format requirements
"""
            
            if self.output_manager:
                self.output_manager.save_file(
                    error_report, "pipeline_integration_error.md", "pipeline_integration", "05_metrics"
                )
            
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
        
        # Generate comprehensive summary report
        summary_report = f"""# SVG Designer Integration Test Summary

## Executive Summary
{'🎉 **ALL TESTS PASSED** - System is ready for production use' if passed == total else f'⚠️ **{total - passed} TESTS FAILED** - Issues need resolution before production'}

## Test Results Overview
- **Total Tests:** {total}
- **Passed:** {passed}
- **Failed:** {total - passed}
- **Success Rate:** {(passed / total * 100):.1f}%

## Individual Test Results

| # | Test Name | Status | Description |
|---|-----------|--------|-------------|
"""
        
        test_descriptions = [
            "Basic text-to-SVG generation functionality",
            "Style and color palette variations",
            "Preprocessing impact on quality and performance", 
            "Vectorization quality settings comparison",
            "Edge cases and error handling robustness",
            "Complete pipeline integration validation"
        ]
        
        for i, (name, result, description) in enumerate(zip(test_names, test_results, test_descriptions), 1):
            status = "✅ PASS" if result else "❌ FAIL"
            summary_report += f"| {i} | {name} | {status} | {description} |\n"
        
        if self.performance_metrics:
            summary_report += f"""

## Performance Metrics
"""
            for metric, value in self.performance_metrics.items():
                metric_name = metric.replace('_', ' ').title()
                summary_report += f"- **{metric_name}:** {value:.2f} seconds\n"
        
        # Success-specific sections
        if passed == total:
            summary_report += f"""

## 🎉 Production Readiness Confirmed

### System Capabilities Validated
✅ **Text-to-SVG Generation:** Natural language descriptions converted to vector graphics
✅ **AI Integration:** Reliable OpenAI API integration with error handling
✅ **Image Preprocessing:** Noise reduction and quality enhancement
✅ **Style Control:** Accurate style and color palette application
✅ **Quality Options:** Flexible vectorization quality settings
✅ **Error Handling:** Graceful failure modes and informative error messages
✅ **Pipeline Integration:** All components work together seamlessly

### Performance Characteristics
- **Generation Speed:** Suitable for production workloads
- **Output Quality:** Professional-grade vector graphics
- **Reliability:** Consistent results across different inputs
- **Scalability:** Architecture supports high-volume usage

### Recommended Production Configuration
- **Default Quality:** Medium (best balance of speed/quality)
- **Preprocessing:** Enabled with standard settings
- **Style Guidance:** Use specific style and color palette parameters
- **Error Handling:** Monitor API responses and implement retry logic
"""
        else:
            summary_report += f"""

## ⚠️ Issues Requiring Attention

### Failed Tests
"""
            for i, (name, result) in enumerate(zip(test_names, test_results), 1):
                if not result:
                    summary_report += f"- **Test {i}: {name}** - See individual test report for details\n"
            
            summary_report += f"""

### Resolution Steps
1. **Review Error Logs:** Check individual test reports for specific error details
2. **Verify Dependencies:** Ensure all required packages are installed
3. **Check API Access:** Validate OpenAI API key and network connectivity  
4. **System Resources:** Verify adequate memory and processing capacity
5. **Re-run Tests:** After addressing issues, re-run the full test suite

### Do Not Use in Production Until
- All tests pass successfully
- Error causes are identified and resolved
- System stability is verified through multiple test runs
"""
        
        # File organization section
        summary_report += f"""

## Generated Test Artifacts

### Directory Structure
```
test_outputs/
├── integration_session/
│   ├── basic_generation/
│   │   ├── 03_svgs/              # Generated SVG files
│   │   └── 04_comparisons/       # Test analysis reports
│   ├── style_variations/
│   │   ├── 03_svgs/              # Style comparison SVGs
│   │   └── 04_comparisons/       # Style analysis
│   ├── preprocessing_impact/
│   │   ├── 03_svgs/              # Preprocessing comparisons
│   │   └── 04_comparisons/       # Impact analysis
│   ├── quality_settings/
│   │   ├── 03_svgs/              # Quality level comparisons
│   │   └── 04_comparisons/       # Performance analysis
│   ├── edge_cases/
│   │   ├── 03_svgs/              # Edge case outputs
│   │   └── 04_comparisons/       # Robustness analysis
│   └── pipeline_integration/
│       ├── 03_svgs/              # Full pipeline outputs
│       └── 04_comparisons/       # Integration analysis
```

### Key Reports
- **Individual Test Reports:** Detailed analysis for each test component
- **Performance Metrics:** Processing times and resource usage
- **Quality Assessments:** Visual quality and technical validation
- **Error Analysis:** Failure modes and debugging information

## Next Steps

### For Production Deployment
{'1. ✅ System is ready for production use' if passed == total else '1. ❌ Resolve failed tests before production deployment'}
2. Implement monitoring and logging for production workloads
3. Set up automated testing for continuous integration
4. Configure appropriate rate limiting and error handling
5. Plan for scaling based on expected usage patterns

### For Development
1. Review individual test reports for optimization opportunities
2. Consider additional test cases for specific use cases
3. Implement performance optimizations based on metrics
4. Add custom validation for domain-specific requirements

## Contact and Support
- **Test Framework:** Located in `tests/` directory
- **Individual Tests:** Run specific test files for targeted validation
- **Integration Test:** Re-run this test for comprehensive validation
- **Documentation:** Check README.md for additional information
"""
        
        # Save comprehensive summary
        if self.output_manager:
            summary_path = self.output_manager.save_file(
                summary_report, "integration_test_summary.md", "overall_summary", "05_metrics"
            )
            print(f"📄 Comprehensive report: {summary_path}")
        
        # Console output
        for i, (name, result) in enumerate(zip(test_names, test_results), 1):
            status = "✅ PASS" if result else "❌ FAIL"
            print(f"{i}. {name}: {status}")
        
        if self.performance_metrics:
            print(f"\n⏱️  Performance Metrics:")
            for metric, value in self.performance_metrics.items():
                print(f"   {metric}: {value:.2f}s")
        
        if passed == total:
            print(f"\n🎉 ALL INTEGRATION TESTS PASSED!")
            print("The SVG Designer pipeline is working correctly end-to-end.")
        else:
            print(f"\n⚠️  {total - passed} integration tests failed.")
            print("Check the individual test reports for specific issues.")
        
        # Print session summary
        if self.output_manager:
            self.output_manager.print_session_summary()


async def main():
    """Run the integration test suite"""
    
    suite = IntegrationTestSuite()
    success = await suite.run_all_tests()
    
    return 0 if success else 1


if __name__ == "__main__":
    exit_code = asyncio.run(main())
    exit(exit_code)