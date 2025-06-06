#!/usr/bin/env python3
import asyncio
from typing import Dict, List, Optional, Any
from fastmcp import FastMCP
from pydantic import BaseModel, Field
import xml.etree.ElementTree as ET
import re
import math

mcp = FastMCP("SVG Designer")

class SVGGenerationRequest(BaseModel):
    description: str = Field(..., description="Natural language description of the desired logo/icon")
    style: str = Field(default="modern", description="Style preset: modern, classic, minimalist, tech, creative")
    primary_color: str = Field(default="#3B82F6", description="Primary color (hex format)")
    secondary_color: Optional[str] = Field(default=None, description="Secondary color (hex format)")
    background_color: str = Field(default="transparent", description="Background color or 'transparent'")
    size: int = Field(default=200, description="SVG size in pixels (width and height)")
    include_text: bool = Field(default=False, description="Whether to include text in the design")
    text_content: Optional[str] = Field(default=None, description="Text to include if include_text is True")

class SVGPreset:
    @staticmethod
    def get_style_config(style: str) -> Dict[str, Any]:
        styles = {
            "modern": {
                "stroke_width": 2,
                "corner_radius": 8,
                "font_family": "Arial, sans-serif",
                "font_weight": "600",
                "use_gradients": True,
                "shadow": True
            },
            "classic": {
                "stroke_width": 1.5,
                "corner_radius": 2,
                "font_family": "Times, serif",
                "font_weight": "400",
                "use_gradients": False,
                "shadow": False
            },
            "minimalist": {
                "stroke_width": 1,
                "corner_radius": 0,
                "font_family": "Helvetica, sans-serif",
                "font_weight": "300",
                "use_gradients": False,
                "shadow": False
            },
            "tech": {
                "stroke_width": 2,
                "corner_radius": 4,
                "font_family": "Courier, monospace",
                "font_weight": "500",
                "use_gradients": True,
                "shadow": True
            },
            "creative": {
                "stroke_width": 3,
                "corner_radius": 12,
                "font_family": "Comic Sans MS, cursive",
                "font_weight": "bold",
                "use_gradients": True,
                "shadow": True
            }
        }
        return styles.get(style, styles["modern"])

class SVGGenerator:
    def __init__(self):
        self.shape_templates = {
            "circle": self._create_circle,
            "square": self._create_square,
            "triangle": self._create_triangle,
            "diamond": self._create_diamond,
            "star": self._create_star,
            "hexagon": self._create_hexagon,
            "heart": self._create_heart,
            "arrow": self._create_arrow
        }
        
    def generate_svg(self, request: SVGGenerationRequest) -> str:
        style_config = SVGPreset.get_style_config(request.style)
        
        # Parse description to determine shape and elements
        shape_type = self._detect_shape(request.description)
        elements = self._parse_elements(request.description)
        
        # Create SVG structure
        svg_elements = []
        
        # Add background if not transparent
        if request.background_color != "transparent":
            svg_elements.append(f'<rect width="100%" height="100%" fill="{request.background_color}"/>')
        
        # Add gradient definitions if needed
        if style_config["use_gradients"]:
            svg_elements.append(self._create_gradient_defs(request.primary_color, request.secondary_color))
        
        # Create main shape
        main_shape = self._create_main_shape(shape_type, request, style_config, elements)
        svg_elements.append(main_shape)
        
        # Add text if requested
        if request.include_text and request.text_content:
            text_element = self._create_text_element(request.text_content, request, style_config)
            svg_elements.append(text_element)
        
        # Combine into final SVG
        svg_content = f'''<svg width="{request.size}" height="{request.size}" viewBox="0 0 {request.size} {request.size}" xmlns="http://www.w3.org/2000/svg">
{chr(10).join(svg_elements)}
</svg>'''
        
        return svg_content
    
    def _detect_shape(self, description: str) -> str:
        description_lower = description.lower()
        
        shape_keywords = {
            "circle": ["circle", "round", "circular", "ball", "orb"],
            "square": ["square", "box", "cube", "rectangular"],
            "triangle": ["triangle", "arrow", "peak", "mountain"],
            "diamond": ["diamond", "rhombus", "gem"],
            "star": ["star", "asterisk", "sparkle"],
            "hexagon": ["hexagon", "hex", "honeycomb"],
            "heart": ["heart", "love", "romantic"],
            "arrow": ["arrow", "pointer", "direction"]
        }
        
        for shape, keywords in shape_keywords.items():
            if any(keyword in description_lower for keyword in keywords):
                return shape
        
        return "circle"  # Default
    
    def _parse_elements(self, description: str) -> List[str]:
        elements = []
        description_lower = description.lower()
        
        element_keywords = {
            "tech": ["tech", "technology", "digital", "code", "computer"],
            "nature": ["tree", "leaf", "flower", "plant", "nature"],
            "business": ["business", "corporate", "professional", "office"],
            "creative": ["creative", "art", "design", "colorful"],
            "minimal": ["minimal", "simple", "clean", "basic"]
        }
        
        for element, keywords in element_keywords.items():
            if any(keyword in description_lower for keyword in keywords):
                elements.append(element)
        
        return elements if elements else ["basic"]
    
    def _create_main_shape(self, shape_type: str, request: SVGGenerationRequest, style_config: Dict, elements: List[str]) -> str:
        if shape_type in self.shape_templates:
            return self.shape_templates[shape_type](request, style_config, elements)
        return self._create_circle(request, style_config, elements)
    
    def _create_circle(self, request: SVGGenerationRequest, style_config: Dict, elements: List[str]) -> str:
        center = request.size // 2
        radius = center - 20
        
        fill_color = f"url(#gradient)" if style_config["use_gradients"] else request.primary_color
        
        circle = f'<circle cx="{center}" cy="{center}" r="{radius}" fill="{fill_color}" stroke="{request.secondary_color or request.primary_color}" stroke-width="{style_config["stroke_width"]}"/>'
        
        if "tech" in elements:
            # Add tech elements like circuit patterns
            circuit = self._create_circuit_pattern(center, radius // 2, request.secondary_color or "#ffffff")
            return circle + circuit
        
        return circle
    
    def _create_square(self, request: SVGGenerationRequest, style_config: Dict, elements: List[str]) -> str:
        size = request.size - 40
        x = y = 20
        
        fill_color = f"url(#gradient)" if style_config["use_gradients"] else request.primary_color
        
        return f'<rect x="{x}" y="{y}" width="{size}" height="{size}" rx="{style_config["corner_radius"]}" fill="{fill_color}" stroke="{request.secondary_color or request.primary_color}" stroke-width="{style_config["stroke_width"]}"/>'
    
    def _create_triangle(self, request: SVGGenerationRequest, style_config: Dict, elements: List[str]) -> str:
        center = request.size // 2
        size = request.size - 40
        
        points = f"{center},{20} {20},{size} {request.size-20},{size}"
        fill_color = f"url(#gradient)" if style_config["use_gradients"] else request.primary_color
        
        return f'<polygon points="{points}" fill="{fill_color}" stroke="{request.secondary_color or request.primary_color}" stroke-width="{style_config["stroke_width"]}"/>'
    
    def _create_diamond(self, request: SVGGenerationRequest, style_config: Dict, elements: List[str]) -> str:
        center = request.size // 2
        size = request.size - 40
        
        points = f"{center},{20} {request.size-20},{center} {center},{request.size-20} {20},{center}"
        fill_color = f"url(#gradient)" if style_config["use_gradients"] else request.primary_color
        
        return f'<polygon points="{points}" fill="{fill_color}" stroke="{request.secondary_color or request.primary_color}" stroke-width="{style_config["stroke_width"]}"/>'
    
    def _create_star(self, request: SVGGenerationRequest, style_config: Dict, elements: List[str]) -> str:
        center = request.size // 2
        outer_radius = center - 20
        inner_radius = outer_radius * 0.4
        
        points = []
        for i in range(10):
            angle = (i * math.pi) / 5
            radius = outer_radius if i % 2 == 0 else inner_radius
            x = center + radius * math.cos(angle - math.pi/2)
            y = center + radius * math.sin(angle - math.pi/2)
            points.append(f"{x:.1f},{y:.1f}")
        
        fill_color = f"url(#gradient)" if style_config["use_gradients"] else request.primary_color
        
        return f'<polygon points="{" ".join(points)}" fill="{fill_color}" stroke="{request.secondary_color or request.primary_color}" stroke-width="{style_config["stroke_width"]}"/>'
    
    def _create_hexagon(self, request: SVGGenerationRequest, style_config: Dict, elements: List[str]) -> str:
        center = request.size // 2
        radius = center - 20
        
        points = []
        for i in range(6):
            angle = (i * math.pi) / 3
            x = center + radius * math.cos(angle)
            y = center + radius * math.sin(angle)
            points.append(f"{x:.1f},{y:.1f}")
        
        fill_color = f"url(#gradient)" if style_config["use_gradients"] else request.primary_color
        
        return f'<polygon points="{" ".join(points)}" fill="{fill_color}" stroke="{request.secondary_color or request.primary_color}" stroke-width="{style_config["stroke_width"]}"/>'
    
    def _create_heart(self, request: SVGGenerationRequest, style_config: Dict, elements: List[str]) -> str:
        center = request.size // 2
        fill_color = f"url(#gradient)" if style_config["use_gradients"] else request.primary_color
        
        # Simplified heart shape using path
        path = f"M{center},{center-20} C{center-30},{center-40} {center-60},{center-20} {center},{center+10} C{center+60},{center-20} {center+30},{center-40} {center},{center-20} Z"
        
        return f'<path d="{path}" fill="{fill_color}" stroke="{request.secondary_color or request.primary_color}" stroke-width="{style_config["stroke_width"]}"/>'
    
    def _create_arrow(self, request: SVGGenerationRequest, style_config: Dict, elements: List[str]) -> str:
        center = request.size // 2
        fill_color = f"url(#gradient)" if style_config["use_gradients"] else request.primary_color
        
        # Arrow pointing right
        points = f"{40},{center} {center},{40} {center-20},{center-20} {request.size-40},{center-20} {request.size-40},{center+20} {center-20},{center+20} {center},{request.size-40}"
        
        return f'<polygon points="{points}" fill="{fill_color}" stroke="{request.secondary_color or request.primary_color}" stroke-width="{style_config["stroke_width"]}"/>'
    
    def _create_gradient_defs(self, primary_color: str, secondary_color: Optional[str]) -> str:
        if not secondary_color:
            # Create a lighter version of primary color
            secondary_color = self._lighten_color(primary_color, 0.3)
        
        return f'''<defs>
    <linearGradient id="gradient" x1="0%" y1="0%" x2="100%" y2="100%">
        <stop offset="0%" style="stop-color:{primary_color};stop-opacity:1" />
        <stop offset="100%" style="stop-color:{secondary_color};stop-opacity:1" />
    </linearGradient>
</defs>'''
    
    def _create_text_element(self, text: str, request: SVGGenerationRequest, style_config: Dict) -> str:
        center = request.size // 2
        font_size = min(request.size // 8, 24)
        
        return f'''<text x="{center}" y="{center + font_size//2}" text-anchor="middle" font-family="{style_config["font_family"]}" font-size="{font_size}" font-weight="{style_config["font_weight"]}" fill="{request.secondary_color or "#ffffff"}">{text}</text>'''
    
    def _create_circuit_pattern(self, center: int, radius: int, color: str) -> str:
        patterns = []
        
        # Create simple circuit-like lines
        for i in range(4):
            angle = (i * math.pi) / 2
            x1 = center + (radius * 0.5) * math.cos(angle)
            y1 = center + (radius * 0.5) * math.sin(angle)
            x2 = center + radius * math.cos(angle)
            y2 = center + radius * math.sin(angle)
            
            patterns.append(f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" stroke="{color}" stroke-width="2"/>')
            patterns.append(f'<circle cx="{x2:.1f}" cy="{y2:.1f}" r="3" fill="{color}"/>')
        
        return "".join(patterns)
    
    def _lighten_color(self, hex_color: str, factor: float) -> str:
        # Remove # if present
        hex_color = hex_color.lstrip('#')
        
        # Convert to RGB
        r = int(hex_color[0:2], 16)
        g = int(hex_color[2:4], 16)
        b = int(hex_color[4:6], 16)
        
        # Lighten
        r = min(255, int(r + (255 - r) * factor))
        g = min(255, int(g + (255 - g) * factor))
        b = min(255, int(b + (255 - b) * factor))
        
        return f"#{r:02x}{g:02x}{b:02x}"

# Initialize generator
svg_generator = SVGGenerator()

@mcp.tool()
def generate_svg_logo(
    description: str,
    style: str = "modern",
    primary_color: str = "#3B82F6",
    secondary_color: str = None,
    background_color: str = "transparent",
    size: int = 200,
    include_text: bool = False,
    text_content: str = None
) -> str:
    """Generate an SVG logo or icon from a natural language description.
    
    Args:
        description: Natural language description of the desired logo/icon
        style: Style preset (modern, classic, minimalist, tech, creative)
        primary_color: Primary color in hex format (default: #3B82F6)
        secondary_color: Secondary color in hex format (optional)
        background_color: Background color or 'transparent' (default: transparent)
        size: SVG size in pixels (default: 200)
        include_text: Whether to include text in the design (default: False)
        text_content: Text to include if include_text is True
    
    Returns:
        Complete SVG code as a string
    """
    
    request = SVGGenerationRequest(
        description=description,
        style=style,
        primary_color=primary_color,
        secondary_color=secondary_color,
        background_color=background_color,
        size=size,
        include_text=include_text,
        text_content=text_content
    )
    
    try:
        svg_code = svg_generator.generate_svg(request)
        
        # Validate SVG
        try:
            ET.fromstring(svg_code)
        except ET.ParseError as e:
            return f"Error: Generated invalid SVG - {str(e)}"
        
        return svg_code
        
    except Exception as e:
        return f"Error generating SVG: {str(e)}"

@mcp.tool()
def list_available_styles() -> Dict[str, Dict[str, Any]]:
    """List all available style presets with their configurations.
    
    Returns:
        Dictionary of style names and their configuration details
    """
    
    styles = {}
    style_names = ["modern", "classic", "minimalist", "tech", "creative"]
    
    for style in style_names:
        styles[style] = SVGPreset.get_style_config(style)
    
    return styles

@mcp.tool()
def optimize_svg(svg_code: str) -> str:
    """Optimize SVG code by removing unnecessary whitespace and formatting.
    
    Args:
        svg_code: SVG code to optimize
        
    Returns:
        Optimized SVG code
    """
    
    try:
        # Parse and reformat
        root = ET.fromstring(svg_code)
        
        # Remove extra whitespace
        def clean_element(elem):
            if elem.text:
                elem.text = elem.text.strip()
            if elem.tail:
                elem.tail = elem.tail.strip()
            for child in elem:
                clean_element(child)
        
        clean_element(root)
        
        # Convert back to string
        optimized = ET.tostring(root, encoding='unicode')
        
        # Remove extra newlines and spaces
        optimized = re.sub(r'\s+', ' ', optimized)
        optimized = re.sub(r'>\s+<', '><', optimized)
        
        return optimized
        
    except ET.ParseError as e:
        return f"Error: Invalid SVG format - {str(e)}"
    except Exception as e:
        return f"Error optimizing SVG: {str(e)}"

if __name__ == "__main__":
    mcp.run()