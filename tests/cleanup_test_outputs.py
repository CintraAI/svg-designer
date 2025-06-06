#!/usr/bin/env python3
"""
Test Output Cleanup Utility
Provides convenient commands for managing test artifacts and storage
"""

import argparse
import sys
from pathlib import Path

# Add parent directory to path for imports
sys.path.append(str(Path(__file__).parent))

from test_utils import (
    cleanup_test_outputs, get_storage_stats, cleanup_by_size, 
    cleanup_by_age, cleanup_empty_sessions
)


def main():
    parser = argparse.ArgumentParser(
        description="Manage SVG Designer test output artifacts",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  %(prog)s --stats                    # Show storage usage
  %(prog)s --keep 3                   # Keep only 3 most recent sessions
  %(prog)s --max-size 50              # Clean until under 50MB
  %(prog)s --max-age 3                # Remove sessions older than 3 days
  %(prog)s --empty                    # Remove empty sessions
  %(prog)s --all                      # Clean everything except current session
        """
    )
    
    parser.add_argument(
        '--stats', '-s',
        action='store_true',
        help='Show storage usage statistics'
    )
    
    parser.add_argument(
        '--keep', '-k',
        type=int,
        default=None,
        metavar='N',
        help='Keep only N most recent sessions (default: 5)'
    )
    
    parser.add_argument(
        '--max-size', '-m',
        type=float,
        default=None,
        metavar='MB',
        help='Clean up until total size is under MB megabytes'
    )
    
    parser.add_argument(
        '--max-age', '-a',
        type=int,
        default=None,
        metavar='DAYS',
        help='Remove sessions older than DAYS days'
    )
    
    parser.add_argument(
        '--empty', '-e',
        action='store_true',
        help='Remove empty session directories'
    )
    
    parser.add_argument(
        '--all',
        action='store_true',
        help='Remove all test outputs except current session'
    )
    
    parser.add_argument(
        '--dry-run', '-n',
        action='store_true',
        help='Show what would be done without actually doing it'
    )
    
    args = parser.parse_args()
    
    # If no specific action, show stats and basic cleanup
    if not any([args.stats, args.keep is not None, args.max_size is not None, 
                args.max_age is not None, args.empty, args.all]):
        print("🧹 SVG Designer Test Cleanup Utility")
        print("=" * 45)
        print()
        
        # Show current stats
        get_storage_stats()
        
        # Suggest cleanup if storage is high
        stats = get_storage_stats()
        if stats['total_size_mb'] > 50:
            print("💡 Storage usage is high. Consider running:")
            print("   python cleanup_test_outputs.py --keep 3")
            print("   python cleanup_test_outputs.py --max-size 50")
        
        return
    
    if args.dry_run:
        print("🔍 DRY RUN MODE - No files will be deleted")
        print()
    
    if args.stats:
        get_storage_stats()
        return
    
    if args.all:
        if args.dry_run:
            print("Would remove all test sessions except current")
        else:
            print("🗑️  Removing all test sessions except current...")
            cleanup_test_outputs(keep_recent=1)
        return
    
    # Execute cleanup operations in order
    if args.empty:
        if args.dry_run:
            print("Would remove empty session directories")
        else:
            print("🗑️  Removing empty sessions...")
            cleanup_empty_sessions()
            print()
    
    if args.max_age is not None:
        if args.dry_run:
            print(f"Would remove sessions older than {args.max_age} days")
        else:
            print(f"🗑️  Removing sessions older than {args.max_age} days...")
            cleanup_by_age(args.max_age)
            print()
    
    if args.max_size is not None:
        if args.dry_run:
            print(f"Would clean up until total size is under {args.max_size} MB")
        else:
            print(f"🗑️  Cleaning up until size is under {args.max_size} MB...")
            cleanup_by_size(args.max_size)
            print()
    
    if args.keep is not None:
        if args.dry_run:
            print(f"Would keep only {args.keep} most recent sessions")
        else:
            print(f"🗑️  Keeping only {args.keep} most recent sessions...")
            cleanup_test_outputs(args.keep)
            print()
    
    # Show final stats
    if not args.dry_run and not args.stats:
        print("📊 Final storage usage:")
        get_storage_stats()


if __name__ == "__main__":
    main()