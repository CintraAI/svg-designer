"""
SVG Designer Dagger Module

A Dagger module for generating SVG graphics from text descriptions using AI.
Transform text descriptions into professional SVG logos and icons instantly.
"""

import dagger
from dagger import dag, function, object_type
from typing import Optional, List
import tempfile
import os


@object_type
class SvgDesigner:
    """SVG Designer Dagger module for AI-powered SVG generation."""

    @function
    async def generate_svg(
        self,
        description: str,
        openai_api_key: dagger.Secret,
        style: Optional[str] = "minimalist",
        color_palette: Optional[str] = "monochrome", 
        size: Optional[str] = "512x512",
        vector_quality: Optional[str] = "medium",
        preprocess: Optional[bool] = True,
        num_variants: Optional[int] = 1,
    ) -> dagger.Directory:
        """
        Generate SVG graphics from text descriptions.
        
        Args:
            description: Text description of the desired SVG (e.g., "modern coffee cup logo")
            openai_api_key: OpenAI API key for image generation
            style: Style variant - minimalist, tech, creative, abstract, classic
            color_palette: Color scheme - monochrome, bold, vibrant, pastel, neutral
            size: Output dimensions (e.g., "512x512", "1024x1024")
            vector_quality: Quality level - fast, medium, high
            preprocess: Apply advanced image preprocessing for better vectorization
            num_variants: Number of design variations to generate (1-5)
            
        Returns:
            Directory containing generated SVG files and metadata
        """
        return (
            dag.container()
            .from_("python:3.11-slim")
            .with_exec(["apt-get", "update"])
            .with_exec(["apt-get", "install", "-y", "build-essential", "pkg-config", "libopencv-dev"])
            .with_exec(["pip", "install", "poetry"])
            .with_directory("/src", dag.host().directory("."))
            .with_workdir("/src")
            .with_exec(["poetry", "install", "--no-dev"])
            .with_secret_variable("OPENAI_API_KEY", openai_api_key)
            .with_exec([
                "poetry", "run", "python", "-c",
                f"""
import asyncio
import os
import json
from svg_designer.svg_generator import SVGGenerator
from svg_designer.models import SVGGenerationRequest

async def main():
    generator = SVGGenerator()
    
    request = SVGGenerationRequest(
        description="{description}",
        style="{style}",
        color_palette="{color_palette}",
        size="{size}",
        vector_quality="{vector_quality}",
        preprocess={preprocess},
        num_variants={num_variants}
    )
    
    result = await generator.generate_svg(request)
    
    os.makedirs("/output", exist_ok=True)
    
    if result['success']:
        for i, variant in enumerate(result['variants']):
            filename = f"generated_{{i+1:02d}}.svg"
            with open(f"/output/{{filename}}", 'w') as f:
                f.write(variant['svg'])
        
        # Save metadata
        metadata = {{
            'description': "{description}",
            'style': "{style}",
            'color_palette': "{color_palette}",
            'size': "{size}",
            'vector_quality': "{vector_quality}",
            'preprocess': {preprocess},
            'num_variants': {num_variants},
            'generation_time': result.get('generation_time', 0),
            'success': True
        }}
        
        with open("/output/metadata.json", 'w') as f:
            json.dump(metadata, f, indent=2)
            
        print(f"✅ Generated {{len(result['variants'])}} SVG variant(s)")
    else:
        error_info = {{
            'success': False,
            'error': result['error'],
            'description': "{description}"
        }}
        
        with open("/output/error.json", 'w') as f:
            json.dump(error_info, f, indent=2)
            
        print(f"❌ Generation failed: {{result['error']}}")

asyncio.run(main())
                """
            ])
            .directory("/output")
        )

    @function
    async def test_generation(
        self,
        openai_api_key: dagger.Secret,
    ) -> str:
        """
        Run a test SVG generation to verify the module works correctly.
        
        Args:
            openai_api_key: OpenAI API key for testing
            
        Returns:
            Test results as a string
        """
        result = (
            dag.container()
            .from_("python:3.11-slim")
            .with_exec(["apt-get", "update"])
            .with_exec(["apt-get", "install", "-y", "build-essential", "pkg-config", "libopencv-dev"])
            .with_exec(["pip", "install", "poetry"])
            .with_directory("/src", dag.host().directory("."))
            .with_workdir("/src")
            .with_exec(["poetry", "install", "--no-dev"])
            .with_secret_variable("OPENAI_API_KEY", openai_api_key)
            .with_exec([
                "poetry", "run", "python", "-c",
                """
import asyncio
from svg_designer.svg_generator import SVGGenerator
from svg_designer.models import SVGGenerationRequest

async def test():
    try:
        generator = SVGGenerator()
        
        request = SVGGenerationRequest(
            description="simple geometric circle logo",
            style="minimalist",
            color_palette="monochrome",
            vector_quality="fast",
            preprocess=False
        )
        
        result = await generator.generate_svg(request)
        
        if result['success']:
            svg_size = len(result['variants'][0]['svg'])
            print(f"✅ Test passed: Generated SVG ({svg_size} bytes)")
            print(f"Generation time: {result.get('generation_time', 0):.2f}s")
        else:
            print(f"❌ Test failed: {result['error']}")
            
    except Exception as e:
        print(f"❌ Test error: {str(e)}")

asyncio.run(test())
                """
            ])
            .stdout()
        )
        
        return await result

    @function
    async def run_tests(
        self,
        openai_api_key: dagger.Secret,
    ) -> str:
        """
        Run the full test suite for the SVG Designer module.
        
        Args:
            openai_api_key: OpenAI API key for testing
            
        Returns:
            Test results summary
        """
        result = (
            dag.container()
            .from_("python:3.11-slim")
            .with_exec(["apt-get", "update"])
            .with_exec(["apt-get", "install", "-y", "build-essential", "pkg-config", "libopencv-dev"])
            .with_exec(["pip", "install", "poetry"])
            .with_directory("/src", dag.host().directory("."))
            .with_workdir("/src")
            .with_exec(["poetry", "install"])  # Include dev dependencies for testing
            .with_secret_variable("OPENAI_API_KEY", openai_api_key)
            .with_exec(["poetry", "run", "python", "tests/integration_test.py"])
            .stdout()
        )
        
        return await result

    @function
    async def lint_and_format(self) -> str:
        """
        Run code quality checks and formatting.
        
        Returns:
            Linting and formatting results
        """
        result = (
            dag.container()
            .from_("python:3.11-slim")
            .with_exec(["pip", "install", "poetry"])
            .with_directory("/src", dag.host().directory("."))
            .with_workdir("/src")
            .with_exec(["poetry", "install", "--with", "dev"])
            .with_exec(["poetry", "run", "black", "--check", "svg_designer/", "tests/"])
            .with_exec(["poetry", "run", "flake8", "svg_designer/", "tests/"])
            .with_exec(["poetry", "run", "mypy", "svg_designer/"])
            .stdout()
        )
        
        return await result

    @function
    def example_svg_batch(
        self,
        openai_api_key: dagger.Secret,
    ) -> dagger.Directory:
        """
        Generate a batch of example SVGs showcasing different styles and use cases.
        
        Args:
            openai_api_key: OpenAI API key for generation
            
        Returns:
            Directory containing example SVG files organized by category
        """
        return (
            dag.container()
            .from_("python:3.11-slim")
            .with_exec(["apt-get", "update"])
            .with_exec(["apt-get", "install", "-y", "build-essential", "pkg-config", "libopencv-dev"])
            .with_exec(["pip", "install", "poetry"])
            .with_directory("/src", dag.host().directory("."))
            .with_workdir("/src")
            .with_exec(["poetry", "install", "--no-dev"])
            .with_secret_variable("OPENAI_API_KEY", openai_api_key)
            .with_exec([
                "poetry", "run", "python", "-c",
                """
import asyncio
import os
import json
from svg_designer.svg_generator import SVGGenerator
from svg_designer.models import SVGGenerationRequest

async def generate_examples():
    generator = SVGGenerator()
    
    examples = [
        {
            'category': 'logos',
            'requests': [
                {'description': 'modern tech startup logo with circuit patterns', 'style': 'tech', 'color_palette': 'bold'},
                {'description': 'coffee shop logo with cup and steam', 'style': 'minimalist', 'color_palette': 'monochrome'},
                {'description': 'fitness app logo with dumbbell', 'style': 'creative', 'color_palette': 'vibrant'},
            ]
        },
        {
            'category': 'icons',
            'requests': [
                {'description': 'shopping cart icon', 'style': 'minimalist', 'color_palette': 'neutral', 'size': '64x64'},
                {'description': 'settings gear icon', 'style': 'tech', 'color_palette': 'monochrome', 'size': '64x64'},
                {'description': 'heart health icon', 'style': 'creative', 'color_palette': 'pastel', 'size': '64x64'},
            ]
        },
        {
            'category': 'illustrations',
            'requests': [
                {'description': 'abstract geometric mountain landscape', 'style': 'abstract', 'color_palette': 'neutral'},
                {'description': 'data visualization background pattern', 'style': 'tech', 'color_palette': 'pastel'},
                {'description': 'artistic wave pattern', 'style': 'creative', 'color_palette': 'vibrant'},
            ]
        }
    ]
    
    os.makedirs('/output', exist_ok=True)
    
    for category_info in examples:
        category = category_info['category']
        os.makedirs(f'/output/{category}', exist_ok=True)
        
        for i, req_data in enumerate(category_info['requests']):
            try:
                request = SVGGenerationRequest(**req_data)
                result = await generator.generate_svg(request)
                
                if result['success']:
                    filename = f"{category}_{i+1:02d}_{req_data['description'][:30].replace(' ', '_')}.svg"
                    filepath = f"/output/{category}/{filename}"
                    
                    with open(filepath, 'w') as f:
                        f.write(result['variants'][0]['svg'])
                    
                    print(f"✅ Generated: {category}/{filename}")
                else:
                    print(f"❌ Failed: {req_data['description']} - {result['error']}")
                    
            except Exception as e:
                print(f"❌ Error generating {req_data['description']}: {str(e)}")
    
    # Generate summary
    summary = {
        'total_categories': len(examples),
        'total_requests': sum(len(cat['requests']) for cat in examples),
        'categories': [cat['category'] for cat in examples]
    }
    
    with open('/output/examples_summary.json', 'w') as f:
        json.dump(summary, f, indent=2)
    
    print(f"📁 Generated examples in {len(examples)} categories")

asyncio.run(generate_examples())
                """
            ])
            .directory("/output")
        )