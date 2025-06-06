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
        cleaned_count = 0
        for old_dir in session_dirs[keep_recent:]:
            shutil.rmtree(old_dir)
            print(f"🗑️  Cleaned up old session: {old_dir.name}")
            cleaned_count += 1
        
        if cleaned_count == 0:
            print(f"✅ No cleanup needed (keeping {keep_recent} recent sessions)")
        else:
            print(f"✅ Cleaned {cleaned_count} old sessions")
    
    def get_storage_usage(self) -> dict:
        """Get storage usage statistics for test outputs"""
        if not self.base_dir.exists():
            return {"total_size_mb": 0, "session_count": 0, "sessions": {}}
        
        total_size = 0
        sessions = {}
        
        for session_dir in self.base_dir.iterdir():
            if session_dir.is_dir():
                session_size = 0
                file_count = 0
                
                for file_path in session_dir.rglob("*"):
                    if file_path.is_file():
                        file_size = file_path.stat().st_size
                        session_size += file_size
                        file_count += 1
                
                sessions[session_dir.name] = {
                    "size_mb": round(session_size / (1024 * 1024), 2),
                    "file_count": file_count,
                    "created": datetime.fromtimestamp(session_dir.stat().st_ctime).strftime("%Y-%m-%d %H:%M")
                }
                total_size += session_size
        
        return {
            "total_size_mb": round(total_size / (1024 * 1024), 2),
            "session_count": len(sessions),
            "sessions": sessions
        }
    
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


def cleanup_test_outputs(keep_recent: int = 5):
    """Clean up old test outputs"""
    output_manager.cleanup_old_sessions(keep_recent)


def get_storage_stats():
    """Get and print storage usage statistics"""
    stats = output_manager.get_storage_usage()
    
    print("📊 Test Output Storage Statistics")
    print("=" * 40)
    print(f"Total Size: {stats['total_size_mb']:.2f} MB")
    print(f"Sessions: {stats['session_count']}")
    print()
    
    if stats['sessions']:
        print("Session Details:")
        print("-" * 40)
        for session_name, session_data in sorted(stats['sessions'].items(), reverse=True):
            print(f"📁 {session_name}")
            print(f"   Size: {session_data['size_mb']:.2f} MB")
            print(f"   Files: {session_data['file_count']}")
            print(f"   Created: {session_data['created']}")
            print()
    
    return stats


def cleanup_by_size(max_size_mb: float = 100.0):
    """Clean up sessions until total size is under the specified limit"""
    stats = output_manager.get_storage_usage()
    
    if stats['total_size_mb'] <= max_size_mb:
        print(f"✅ Storage usage ({stats['total_size_mb']:.2f} MB) is under limit ({max_size_mb} MB)")
        return
    
    print(f"🗑️  Storage usage ({stats['total_size_mb']:.2f} MB) exceeds limit ({max_size_mb} MB)")
    print("Cleaning up oldest sessions...")
    
    # Sort sessions by creation time (oldest first)
    session_items = [(name, data) for name, data in stats['sessions'].items()]
    session_items.sort(key=lambda x: x[1]['created'])
    
    total_size = stats['total_size_mb']
    removed_count = 0
    
    for session_name, session_data in session_items:
        if total_size <= max_size_mb:
            break
        
        session_path = output_manager.base_dir / session_name
        if session_path.exists():
            shutil.rmtree(session_path)
            total_size -= session_data['size_mb']
            removed_count += 1
            print(f"🗑️  Removed: {session_name} ({session_data['size_mb']:.2f} MB)")
    
    print(f"✅ Cleaned {removed_count} sessions. New size: {total_size:.2f} MB")


def cleanup_by_age(max_age_days: int = 7):
    """Clean up sessions older than specified days"""
    if not output_manager.base_dir.exists():
        return
    
    import time
    cutoff_time = time.time() - (max_age_days * 24 * 60 * 60)
    
    removed_count = 0
    for session_dir in output_manager.base_dir.iterdir():
        if session_dir.is_dir():
            if session_dir.stat().st_ctime < cutoff_time:
                shutil.rmtree(session_dir)
                print(f"🗑️  Removed old session: {session_dir.name}")
                removed_count += 1
    
    if removed_count == 0:
        print(f"✅ No sessions older than {max_age_days} days found")
    else:
        print(f"✅ Cleaned {removed_count} sessions older than {max_age_days} days")


def cleanup_empty_sessions():
    """Remove empty session directories"""
    if not output_manager.base_dir.exists():
        return
    
    removed_count = 0
    for session_dir in output_manager.base_dir.iterdir():
        if session_dir.is_dir():
            # Check if directory is empty or contains only empty subdirectories
            has_files = False
            for item in session_dir.rglob("*"):
                if item.is_file():
                    has_files = True
                    break
            
            if not has_files:
                shutil.rmtree(session_dir)
                print(f"🗑️  Removed empty session: {session_dir.name}")
                removed_count += 1
    
    if removed_count == 0:
        print("✅ No empty sessions found")
    else:
        print(f"✅ Cleaned {removed_count} empty sessions")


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