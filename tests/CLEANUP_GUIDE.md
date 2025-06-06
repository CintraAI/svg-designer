# Test Output Cleanup Guide

## Overview
The SVG Designer test suite generates organized artifacts in the `test_outputs/` directory. Over time, these can accumulate and consume significant disk space. This guide covers various cleanup strategies and utilities.

## Directory Structure
```
test_outputs/
├── 20250606_111943_examples/        # Example session
├── 20250606_112030_integration/     # Integration test session
├── 20250606_112115_preprocessing/   # Preprocessing test session
└── ...
```

Each session directory contains:
- `01_originals/` - Source images and files
- `02_processed/` - Processed/cleaned versions
- `03_svgs/` - Generated SVG files
- `04_comparisons/` - Analysis and comparison reports
- `05_metrics/` - Performance and summary reports

## Cleanup Methods

### 1. Automated Cleanup Script
The easiest way to manage test outputs:

```bash
# Show current storage usage
python tests/cleanup_test_outputs.py --stats

# Keep only 3 most recent sessions
python tests/cleanup_test_outputs.py --keep 3

# Clean until total size is under 50MB
python tests/cleanup_test_outputs.py --max-size 50

# Remove sessions older than 7 days
python tests/cleanup_test_outputs.py --max-age 7

# Remove empty sessions
python tests/cleanup_test_outputs.py --empty

# See what would be deleted (dry run)
python tests/cleanup_test_outputs.py --keep 3 --dry-run
```

### 2. Programmatic Cleanup
From within Python scripts:

```python
from test_utils import (
    cleanup_test_outputs, get_storage_stats, 
    cleanup_by_size, cleanup_by_age
)

# Show current usage
get_storage_stats()

# Clean old sessions (keep 5 recent)
cleanup_test_outputs(keep_recent=5)

# Clean by size limit
cleanup_by_size(max_size_mb=100.0)

# Clean by age
cleanup_by_age(max_age_days=7)
```

### 3. Manual Cleanup
For selective cleanup:

```bash
# Remove all test outputs
rm -rf test_outputs/

# Remove specific session
rm -rf test_outputs/20250606_111943_examples/

# Check disk usage
du -sh test_outputs/
```

## Cleanup Strategies

### Development Workflow
- Keep 3-5 recent sessions for comparison
- Clean up weekly or when storage exceeds 100MB
- Use `--dry-run` to preview changes

### Continuous Integration
- Clean all outputs except current session after tests
- Use `cleanup_test_outputs(keep_recent=1)`
- Monitor storage usage in CI logs

### Production Deployment
- Remove all test outputs before deployment
- Use `rm -rf test_outputs/` in deployment scripts
- Exclude test_outputs/ from production builds

## Storage Management Tips

### File Type Breakdown
- **PNG files:** Usually largest (0.1-2MB each)
- **SVG files:** Medium size (10-100KB each)  
- **Reports:** Small text files (1-10KB each)

### Optimization
1. **Reduce test image sizes** in test configurations
2. **Limit variant counts** for routine testing
3. **Use fast quality** for development testing
4. **Clean up automatically** in test scripts

### Monitoring
```python
# Check storage usage
from test_utils import get_storage_stats
stats = get_storage_stats()
print(f"Total: {stats['total_size_mb']:.2f} MB")
```

## Automation Examples

### Pre-commit Hook
Add to `.git/hooks/pre-commit`:
```bash
#!/bin/bash
# Clean old test outputs before commit
python tests/cleanup_test_outputs.py --keep 2 --max-size 50
```

### Scheduled Cleanup (cron)
Weekly cleanup at midnight Sunday:
```bash
0 0 * * 0 cd /path/to/svg-designer && python tests/cleanup_test_outputs.py --max-age 7
```

### CI/CD Pipeline
In your build script:
```yaml
after_script:
  - python tests/cleanup_test_outputs.py --all
```

## Recovery and Backup

### Important Sessions
To preserve important test sessions:
```bash
# Copy session to backup location
cp -r test_outputs/20250606_111943_examples/ backups/

# Or exclude from cleanup by renaming
mv test_outputs/20250606_111943_examples/ test_outputs/KEEP_examples/
```

### Recovery
If you accidentally delete important outputs:
- Check if tests can be re-run to regenerate
- Look for backup copies in version control
- Use `git reflog` if outputs were committed

## Troubleshooting

### Permission Issues
```bash
# Fix ownership/permissions
sudo chown -R $USER:$USER test_outputs/
chmod -R 755 test_outputs/
```

### Large Files
Find largest files:
```bash
find test_outputs/ -type f -exec ls -la {} \; | sort -k5 -nr | head -10
```

### Disk Space
Check available space:
```bash
df -h .
du -sh test_outputs/
```

## Best Practices

1. **Regular Cleanup:** Set up automated cleanup
2. **Monitor Usage:** Check storage stats periodically  
3. **Preserve Important Results:** Back up critical test sessions
4. **Use Dry Run:** Preview cleanup operations first
5. **Size Limits:** Set reasonable storage limits
6. **Age Limits:** Remove old sessions automatically
7. **CI Integration:** Clean up in automated workflows

## Configuration

### Default Settings
- Keep 5 recent sessions
- Size limit: 100MB
- Age limit: 7 days
- Auto-clean empty sessions

### Customization
Modify defaults in `test_utils.py`:
```python
# Adjust default values
DEFAULT_KEEP_RECENT = 3
DEFAULT_SIZE_LIMIT_MB = 50.0
DEFAULT_AGE_LIMIT_DAYS = 3
```

This guide ensures efficient storage management while preserving important test artifacts for analysis and debugging.