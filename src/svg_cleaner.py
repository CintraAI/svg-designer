"""
SVG cleaning utilities to remove artifacts and improve quality
"""

import re
import math


class SVGCleaner:
    """Utility class to clean SVG artifacts and improve quality"""
    
    @staticmethod
    def clean_svg_artifacts(svg_content: str) -> str:
        """Remove unwanted artifacts from vectorized SVG"""
        cleaned_svg = svg_content
        
        # Remove elements with problematic colors (likely artifacts)
        unwanted_color_patterns = [
            # White/light colored elements that are likely background artifacts
            r'<(path|rect|polygon|circle|ellipse)[^>]*fill\s*=\s*["\']?\s*(#ffffff|white|#fff)\s*["\']?[^>]*>',
            r'<(path|rect|polygon|circle|ellipse)[^>]*stroke\s*=\s*["\']?\s*(#ffffff|white|#fff)\s*["\']?[^>]*>',
            # Very light gray artifacts
            r'<(path|rect|polygon|circle|ellipse)[^>]*fill\s*=\s*["\']?\s*#[c-f][c-f][c-f][c-f][c-f][c-f]\s*["\']?[^>]*>',
            r'<(path|rect|polygon|circle|ellipse)[^>]*stroke\s*=\s*["\']?\s*#[c-f][c-f][c-f][c-f][c-f][c-f]\s*["\']?[^>]*>',
        ]
        
        for pattern in unwanted_color_patterns:
            cleaned_svg = re.sub(pattern, '', cleaned_svg, flags=re.IGNORECASE)
        
        # Remove gray artifacts based on RGB similarity
        gray_pattern = r'<(path|rect|polygon|circle|ellipse)[^>]*(?:fill|stroke)\s*=\s*["\']?\s*#([0-9a-f]{6})\s*["\']?[^>]*>'
        
        def is_light_gray(match):
            element, color = match.groups()
            try:
                r = int(color[0:2], 16)
                g = int(color[2:4], 16) 
                b = int(color[4:6], 16)
                
                # Check if it's grayish (RGB values are similar)
                is_gray = abs(r - g) <= 10 and abs(g - b) <= 10 and abs(r - b) <= 10
                # Check if it's light (high RGB values)
                is_light = r > 180 and g > 180 and b > 180
                
                return is_gray and is_light
            except:
                return False
        
        cleaned_svg = re.sub(gray_pattern, lambda m: '' if is_light_gray(m) else m.group(0), cleaned_svg, flags=re.IGNORECASE)
        
        # Remove edge elements (likely artifacts at image borders)
        edge_patterns = [
            r'<(path|rect|polygon|circle|ellipse)[^>]*(?:x|cx)\s*=\s*["\']?0(?:\.0+)?["\']?[^>]*>',
            r'<(path|rect|polygon|circle|ellipse)[^>]*(?:y|cy)\s*=\s*["\']?0(?:\.0+)?["\']?[^>]*>',
        ]
        
        for pattern in edge_patterns:
            cleaned_svg = re.sub(pattern, '', cleaned_svg, flags=re.IGNORECASE)
        
        # Remove paths with minimal data (likely artifacts)
        cleaned_svg = re.sub(r'<path[^>]*d\s*=\s*["\'][MmLlHhVvCcSsQqTtAaZz\s,.-]{0,10}["\'][^>]*>', '', cleaned_svg, flags=re.IGNORECASE)
        
        # Remove small elements that are likely artifacts
        cleaned_svg = SVGCleaner._remove_small_elements(cleaned_svg)
        
        # Clean up whitespace
        cleaned_svg = re.sub(r'\s+', ' ', cleaned_svg)
        cleaned_svg = re.sub(r'>\s+<', '><', cleaned_svg)
        
        return cleaned_svg
    
    @staticmethod
    def _remove_small_elements(svg_content: str) -> str:
        """Remove small elements that are likely artifacts"""
        
        # Remove small rectangles
        def filter_rect(match):
            attrs = match.group(1)
            width_match = re.search(r'width\s*=\s*["\']?([\d.]+)', attrs, re.IGNORECASE)
            height_match = re.search(r'height\s*=\s*["\']?([\d.]+)', attrs, re.IGNORECASE)
            
            if width_match and height_match:
                width = float(width_match.group(1))
                height = float(height_match.group(1))
                if width * height < 100:  # Remove small rects
                    return ''
            return match.group(0)
        
        svg_content = re.sub(r'<rect([^>]*)>', filter_rect, svg_content, flags=re.IGNORECASE)
        
        # Remove small circles
        def filter_circle(match):
            attrs = match.group(1)
            r_match = re.search(r'r\s*=\s*["\']?([\d.]+)', attrs, re.IGNORECASE)
            
            if r_match:
                r = float(r_match.group(1))
                if math.pi * r * r < 100:  # Remove small circles
                    return ''
            return match.group(0)
        
        svg_content = re.sub(r'<circle([^>]*)>', filter_circle, svg_content, flags=re.IGNORECASE)
        
        # Remove small ellipses
        def filter_ellipse(match):
            attrs = match.group(1)
            rx_match = re.search(r'rx\s*=\s*["\']?([\d.]+)', attrs, re.IGNORECASE)
            ry_match = re.search(r'ry\s*=\s*["\']?([\d.]+)', attrs, re.IGNORECASE)
            
            if rx_match and ry_match:
                rx = float(rx_match.group(1))
                ry = float(ry_match.group(1))
                if math.pi * rx * ry < 100:  # Remove small ellipses
                    return ''
            return match.group(0)
        
        svg_content = re.sub(r'<ellipse([^>]*)>', filter_ellipse, svg_content, flags=re.IGNORECASE)
        
        # Remove short paths (likely artifacts)
        def filter_path(match):
            attrs = match.group(1)
            d_match = re.search(r'd\s*=\s*["\']([^"\']*)["\']', attrs, re.IGNORECASE)
            
            if d_match:
                d = d_match.group(1)
                if len(d) < 100:  # Remove paths with short d attribute
                    return ''
            return match.group(0)
        
        svg_content = re.sub(r'<path([^>]*)>', filter_path, svg_content, flags=re.IGNORECASE)
        
        return svg_content