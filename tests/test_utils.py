#!/usr/bin/env python3
"""
Test utilities for organizing and managing test artifacts
"""

import os
import shutil
from datetime import datetime
from pathlib import Path
from typing import Optional, Union


class TestOutputManager:
    """Manages organized output directories for test artifacts"""
    
    def __init__(self, base_dir: str = "test_outputs"):
        self.base_dir = Path(base_dir)
        self.session_id = datetime.now().strftime("%Y%m%d_%H%M%S")
        self.current_session_dir = None
        
    def setup_session(self, session_name: Optional[str] = None) -> Path:
        """Create a new session directory for this test run"""
        if session_name:
            self.current_session_dir = self.base_dir / f"{self.session_id}_{session_name}"
        else:
            self.current_session_dir = self.base_dir / self.session_id
        
        self.current_session_dir.mkdir(parents=True, exist_ok=True)
        return self.current_session_dir
    
    def get_test_dir(self, test_name: str) -> Path:
        """Get or create a directory for a specific test"""
        if not self.current_session_dir:
            self.setup_session()
        
        test_dir = self.current_session_dir / test_name
        test_dir.mkdir(exist_ok=True)
        return test_dir
    
    def save_file(self, content: str, filename: str, test_name: str, 
                  subfolder: Optional[str] = None) -> Path:
        """Save a file in the appropriate test directory"""
        test_dir = self.get_test_dir(test_name)
        
        if subfolder:
            save_dir = test_dir / subfolder
            save_dir.mkdir(exist_ok=True)
        else:
            save_dir = test_dir
        
        file_path = save_dir / filename
        
        # Determine write mode based on content type
        if isinstance(content, str):
            with open(file_path, 'w', encoding='utf-8') as f:
                f.write(content)
        else:  # bytes
            with open(file_path, 'wb') as f:
                f.write(content)
        
        return file_path
    
    def save_binary_file(self, data: bytes, filename: str, test_name: str,
                        subfolder: Optional[str] = None) -> Path:
        """Save binary data to a file"""
        test_dir = self.get_test_dir(test_name)
        
        if subfolder:
            save_dir = test_dir / subfolder
            save_dir.mkdir(exist_ok=True)
        else:
            save_dir = test_dir
        
        file_path = save_dir / filename
        with open(file_path, 'wb') as f:
            f.write(data)
        
        return file_path
    
    def create_comparison_set(self, test_name: str, comparison_name: str) -> Path:
        """Create a directory for comparison files (before/after, etc.)"""
        comparison_dir = self.get_test_dir(test_name) / comparison_name
        comparison_dir.mkdir(exist_ok=True)
        return comparison_dir
    
    def get_session_summary(self) -> dict:
        """Get summary of files created in this session"""
        if not self.current_session_dir or not self.current_session_dir.exists():
            return {"session_dir": None, "tests": {}}
        
        summary = {
            "session_dir": str(self.current_session_dir),
            "session_id": self.session_id,
            "tests": {}
        }
        
        for test_dir in self.current_session_dir.iterdir():
            if test_dir.is_dir():
                files = []
                for file_path in test_dir.rglob("*"):
                    if file_path.is_file():
                        rel_path = file_path.relative_to(test_dir)
                        size_kb = file_path.stat().st_size / 1024
                        files.append({
                            "name": str(rel_path),
                            "size_kb": round(size_kb, 2)
                        })
                
                summary["tests"][test_dir.name] = {
                    "file_count": len(files),
                    "files": files
                }
        
        return summary
    
    def cleanup_old_sessions(self, keep_recent: int = 5):
        """Clean up old test session directories, keeping only the most recent"""
        if not self.base_dir.exists():
            return
        
        # Get all session directories sorted by creation time
        session_dirs = []
        for item in self.base_dir.iterdir():
            if item.is_dir() and len(item.name) >= 15:  # Basic timestamp format check
                session_dirs.append(item)
        
        session_dirs.sort(key=lambda x: x.stat().st_mtime, reverse=True)
        
        # Remove old sessions
        for old_dir in session_dirs[keep_recent:]:
            shutil.rmtree(old_dir)
            print(f"🗑️  Cleaned up old session: {old_dir.name}")
    
    def print_session_summary(self):
        """Print a summary of the current session"""
        summary = self.get_session_summary()
        
        if not summary["session_dir"]:
            print("No active test session")
            return
        
        print(f"\n📁 Test Session Summary")
        print(f"Session: {summary['session_id']}")
        print(f"Location: {summary['session_dir']}")
        print("-" * 50)
        
        total_files = 0
        for test_name, test_data in summary["tests"].items():
            file_count = test_data["file_count"]
            total_files += file_count
            
            print(f"📂 {test_name}: {file_count} files")
            
            # Show files organized by type
            svg_files = [f for f in test_data["files"] if f["name"].endswith(".svg")]
            png_files = [f for f in test_data["files"] if f["name"].endswith(".png")]
            other_files = [f for f in test_data["files"] if not f["name"].endswith((".svg", ".png"))]
            
            if svg_files:
                print(f"   🎨 SVG: {len(svg_files)} files")
            if png_files:
                print(f"   🖼️  PNG: {len(png_files)} files")
            if other_files:
                print(f"   📄 Other: {len(other_files)} files")
        
        print(f"\nTotal: {total_files} files across {len(summary['tests'])} tests")


# Global instance for easy use
output_manager = TestOutputManager()


def setup_test_session(session_name: Optional[str] = None) -> TestOutputManager:
    """Setup a new test session and return the manager"""
    output_manager.setup_session(session_name)
    return output_manager


def get_output_manager() -> TestOutputManager:
    """Get the global output manager instance"""
    return output_manager


def cleanup_test_outputs():
    """Clean up old test outputs"""
    output_manager.cleanup_old_sessions()


# Directory structure helpers
def create_standard_test_structure(test_name: str) -> dict:
    """Create standard subdirectories for a test and return paths"""
    base_dir = output_manager.get_test_dir(test_name)
    
    subdirs = {
        "originals": base_dir / "01_originals",
        "processed": base_dir / "02_processed", 
        "svgs": base_dir / "03_svgs",
        "comparisons": base_dir / "04_comparisons",
        "metrics": base_dir / "05_metrics"
    }
    
    for subdir in subdirs.values():
        subdir.mkdir(exist_ok=True)
    
    return subdirs