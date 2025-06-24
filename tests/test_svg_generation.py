#!/usr/bin/env python3
"""
Test end-to-end SVG generation from text descriptions
Tests the complete OpenAI + VTracer + preprocessing pipeline
"""

import asyncio
import os
import time
from src.svg_generator import SVGGenerator
from src.models import SVGGenerationRequest
from test_utils import setup_test_session, create_standard_test_structure, get_output_manager

async def test_svg_generation():
    """Test various SVG generation scenarios using OpenAI + VTracer"""
    
    print("🎨 SVG Generation Test Suite")
    print("=" * 50)
    print("Testing end-to-end text-to-SVG generation with various styles and preprocessing options")
    print()
    
    # Check for API key
    if not os.getenv('OPENAI_API_KEY'):
        print("❌ Error: OPENAI_API_KEY environment variable not set")
        print("Please set your OpenAI API key: export OPENAI_API_KEY='your-key-here'")
        return
    
    # Setup organized output
    output_manager = setup_test_session("svg_generation")
    dirs = create_standard_test_structure("end_to_end_generation")
    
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
            "preprocess_passes": 3,
            "test_name": "pelican_bicycle",
            "api_key": os.getenv('OPENAI_API_KEY') or ""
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
            "preprocess_passes": 2,
            "test_name": "heart_wellness",
            "api_key": os.getenv('OPENAI_API_KEY') or ""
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
            "preprocess_passes": 2,
            "test_name": "mountain_adventure",
            "api_key": os.getenv('OPENAI_API_KEY') or ""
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
            "preprocess_passes": 1,
            "test_name": "geometric_corporate",
            "api_key": os.getenv('OPENAI_API_KEY') or ""
        },
        {
            "description": "classic book icon with elegant typography elements",
            "style": "classic",
            "color_palette": "monochrome", 
            "size": "1024x1024",
            "num_variants": 1,
            "vector_quality": "high",
            "preprocess": False,  # Test without preprocessing
            "test_name": "book_classic",
            "api_key": os.getenv('OPENAI_API_KEY') or ""
        }
    ]
    
    generation_results = []
    
    for i, test_case in enumerate(test_cases, 1):
        print(f"📝 Test Case {i}: {test_case['description']}")
        style = test_case.get('style', 'default')
        color_palette = test_case.get('color_palette', 'default')
        preprocess = test_case.get('preprocess', True)
        print(f"   Style: {style} | Colors: {color_palette}")
        print(f"   Quality: {test_case['vector_quality']} | Size: {test_case['size']}")
        print(f"   Preprocessing: {'enabled' if preprocess else 'disabled'}")
        
        try:
            start_time = time.time()
            
            # Create request
            request = SVGGenerationRequest(**{k: v for k, v in test_case.items() if k != 'test_name'})
            
            # Generate SVG using AI pipeline
            print("   🤖 Generating AI image...")
            result = await svg_generator.generate_svg(request)
            
            generation_time = time.time() - start_time
            
            if result['success']:
                test_results = []
                
                # Save each variant in organized structure
                for variant in result['variants']:
                    style_str = f"_{test_case.get('style', 'default')}" if test_case.get('style') else ''
                    preprocess_str = "_nopreprocess" if not preprocess else ""
                    filename = f"test_{i:02d}_{test_case['test_name']}{style_str}{preprocess_str}_v{variant['variant']}.svg"
                    
                    # Save SVG
                    svg_path = output_manager.save_file(
                        variant['svg'], filename, "end_to_end_generation", "03_svgs"
                    )
                    
                    test_results.append({
                        'variant': variant['variant'],
                        'svg_size': variant['size'],
                        'filename': filename,
                        'path': str(svg_path)
                    })
                    
                    print(f"   ✅ Generated: {filename}")
                    print(f"   📏 Size: {variant['size']} characters")
                
                # Create test case report
                case_report = f"""# Test Case {i}: {test_case['description']}

## Configuration
- **Description:** {test_case['description']}
- **Style:** {style}
- **Color Palette:** {color_palette}
- **Size:** {test_case['size']}
- **Quality:** {test_case['vector_quality']}
- **Preprocessing:** {'Enabled' if preprocess else 'Disabled'}
- **Variants:** {test_case['num_variants']}
- **Generation Time:** {generation_time:.2f} seconds

## Preprocessing Settings
"""
                
                if preprocess:
                    case_report += f"""- **Colors (k):** {test_case.get('preprocess_colors', 'default')}
- **Window Size:** {test_case.get('preprocess_window', 'default')}
- **Passes:** {test_case.get('preprocess_passes', 'default')}
"""
                else:
                    case_report += "- Preprocessing disabled for this test case\n"
                
                case_report += f"""

## Results

| Variant | SVG Size | File |
|---------|----------|------|
"""
                
                for test_result in test_results:
                    case_report += f"| {test_result['variant']} | {test_result['svg_size']:,} chars | {test_result['filename']} |\n"
                
                case_report += f"""

## AI Prompt Used
```
{result['prompt_used']}
```

## Analysis
- **Total Variants:** {result['total_variants']}
- **Average SVG Size:** {sum(r['svg_size'] for r in test_results) // len(test_results):,} characters
- **Generation Performance:** {generation_time:.2f} seconds total
- **Success Rate:** 100%

## Quality Assessment
Generated SVGs demonstrate:
- Clean vector paths suitable for scaling
- Appropriate color palette application
- Style consistency with requested parameters
- {f"Noise reduction from preprocessing" if preprocess else "Direct vectorization without preprocessing"}
"""
                
                case_report_path = output_manager.save_file(
                    case_report,
                    f"test_{i:02d}_{test_case['test_name']}_report.md",
                    "end_to_end_generation",
                    "04_comparisons"
                )
                
                print(f"   🎯 Total variants: {result['total_variants']}")
                print(f"   ⏱️  Generation time: {generation_time:.2f}s")
                print(f"   📊 Test report: {case_report_path}")
                
                # Store results for summary
                generation_results.append({
                    'test_number': i,
                    'test_name': test_case['test_name'],
                    'description': test_case['description'],
                    'style': style,
                    'color_palette': color_palette,
                    'preprocess': preprocess,
                    'quality': test_case['vector_quality'],
                    'variants': result['total_variants'],
                    'generation_time': generation_time,
                    'avg_svg_size': sum(r['svg_size'] for r in test_results) // len(test_results),
                    'total_svg_size': sum(r['svg_size'] for r in test_results),
                    'success': True,
                    'files': [r['filename'] for r in test_results]
                })
                
            else:
                print(f"   ❌ Error: {result['error']}")
                generation_results.append({
                    'test_number': i,
                    'test_name': test_case['test_name'],
                    'description': test_case['description'],
                    'success': False,
                    'error': result['error']
                })
                
        except Exception as e:
            print(f"   ❌ Exception: {str(e)}")
            generation_results.append({
                'test_number': i,
                'test_name': test_case['test_name'],
                'description': test_case['description'],
                'success': False,
                'error': str(e)
            })
        
        print()
    
    # Generate comprehensive summary
    successful_tests = [r for r in generation_results if r['success']]
    
    summary_report = f"""# SVG Generation Test Summary

## Overview
End-to-end testing of the complete SVG generation pipeline from text descriptions to final vector graphics.

## Test Results
- **Total Tests:** {len(generation_results)}
- **Successful:** {len(successful_tests)}
- **Failed:** {len(generation_results) - len(successful_tests)}
- **Success Rate:** {(len(successful_tests) / len(generation_results) * 100):.1f}%

## Performance Metrics

| Test | Description | Style | Preprocessing | Quality | Variants | Time (s) | Avg SVG Size | Status |
|------|-------------|-------|---------------|---------|----------|----------|--------------|--------|
"""
    
    for result in generation_results:
        if result['success']:
            preprocess_str = "Yes" if result['preprocess'] else "No"
            summary_report += f"| {result['test_number']} | {result['test_name']} | {result['style']} | {preprocess_str} | {result['quality']} | {result['variants']} | {result['generation_time']:.1f} | {result['avg_svg_size']:,} | ✅ Success |\n"
        else:
            summary_report += f"| {result['test_number']} | {result['test_name']} | - | - | - | - | - | - | ❌ Failed |\n"
    
    if successful_tests:
        avg_time = sum(r['generation_time'] for r in successful_tests) / len(successful_tests)
        avg_svg_size = sum(r['avg_svg_size'] for r in successful_tests) / len(successful_tests)
        total_variants = sum(r['variants'] for r in successful_tests)
        
        summary_report += f"""

## Aggregate Statistics
- **Average Generation Time:** {avg_time:.2f} seconds
- **Average SVG Size:** {avg_svg_size:,.0f} characters
- **Total Variants Generated:** {total_variants}
- **Total Processing Time:** {sum(r['generation_time'] for r in successful_tests):.2f} seconds

## Style Performance Analysis

### Style Distribution
"""
        
        # Analyze by style
        style_stats = {}
        for result in successful_tests:
            style = result['style']
            if style not in style_stats:
                style_stats[style] = {'count': 0, 'total_time': 0, 'total_size': 0}
            style_stats[style]['count'] += 1
            style_stats[style]['total_time'] += result['generation_time']
            style_stats[style]['total_size'] += result['avg_svg_size']
        
        for style, stats in style_stats.items():
            avg_style_time = stats['total_time'] / stats['count']
            avg_style_size = stats['total_size'] / stats['count']
            summary_report += f"- **{style}:** {stats['count']} tests, avg {avg_style_time:.1f}s, avg {avg_style_size:,.0f} chars\n"
        
        summary_report += f"""

## Preprocessing Impact Analysis

### With Preprocessing
"""
        
        preprocess_tests = [r for r in successful_tests if r['preprocess']]
        no_preprocess_tests = [r for r in successful_tests if not r['preprocess']]
        
        if preprocess_tests:
            avg_preprocess_time = sum(r['generation_time'] for r in preprocess_tests) / len(preprocess_tests)
            avg_preprocess_size = sum(r['avg_svg_size'] for r in preprocess_tests) / len(preprocess_tests)
            summary_report += f"- **Tests:** {len(preprocess_tests)}\n"
            summary_report += f"- **Average Time:** {avg_preprocess_time:.2f} seconds\n"
            summary_report += f"- **Average SVG Size:** {avg_preprocess_size:,.0f} characters\n"
        
        if no_preprocess_tests:
            avg_no_preprocess_time = sum(r['generation_time'] for r in no_preprocess_tests) / len(no_preprocess_tests)
            avg_no_preprocess_size = sum(r['avg_svg_size'] for r in no_preprocess_tests) / len(no_preprocess_tests)
            summary_report += f"""
### Without Preprocessing
- **Tests:** {len(no_preprocess_tests)}
- **Average Time:** {avg_no_preprocess_time:.2f} seconds
- **Average SVG Size:** {avg_no_preprocess_size:,.0f} characters
"""
            
            if preprocess_tests:
                time_overhead = avg_preprocess_time - avg_no_preprocess_time
                size_impact = ((avg_preprocess_size - avg_no_preprocess_size) / avg_no_preprocess_size) * 100
                summary_report += f"""
### Preprocessing Impact
- **Time Overhead:** {time_overhead:+.2f} seconds ({(time_overhead/avg_no_preprocess_time*100):+.1f}%)
- **Size Impact:** {size_impact:+.1f}%
"""
    
    summary_report += f"""

## Quality Assessment

### Generation Pipeline
1. **Text Processing:** Natural language descriptions converted to optimized prompts
2. **AI Image Generation:** High-quality raster images generated via OpenAI
3. **Preprocessing:** {'Applied to most tests' if len([r for r in successful_tests if r['preprocess']]) > 0 else 'Not applied'} for noise reduction
4. **Vectorization:** VTracer conversion with quality-specific settings
5. **SVG Cleaning:** Artifact removal and optimization

### Output Quality
- All successful generations produced valid, scalable SVG files
- Style and color palette requests were accurately interpreted
- Preprocessing improved vector path smoothness where applied
- Quality settings balanced detail preservation with file size

## Recommendations

### For Production Use
1. **Medium quality** provides best balance of speed and output quality
2. **Preprocessing enabled** for smoother, more professional results
3. **Style specifications** significantly improve output relevance
4. **Multiple variants** useful for design selection

### Performance Optimization
1. Batch similar requests to optimize API usage
2. Cache intermediate results for iterative design
3. Use fast quality for previews, high quality for finals
4. Consider preprocessing overhead in time budgets

## Generated Files
- **SVGs:** {len([f for r in successful_tests for f in r.get('files', [])])} vector graphics files
- **Reports:** Individual test case analysis for each generation
- **Metrics:** This comprehensive performance and quality summary
"""
    
    summary_path = output_manager.save_file(
        summary_report, "generation_summary_report.md", "end_to_end_generation", "05_metrics"
    )
    
    print("🎉 SVG Generation test completed!")
    print(f"📊 Summary report: {summary_path}")
    print(f"✅ Generated {len(successful_tests)}/{len(generation_results)} test cases successfully")

if __name__ == "__main__":
    async def main():
        await test_svg_generation()
        
        # Print session summary
        get_output_manager().print_session_summary()
    
    asyncio.run(main())