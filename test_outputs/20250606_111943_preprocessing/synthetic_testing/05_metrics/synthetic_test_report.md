# Synthetic Image Preprocessing Results

**Test Image:** Synthetic with controlled noise patterns
- Salt and pepper noise (5% of pixels)
- Gaussian noise (σ=20)
- Base geometric shapes for reference

**Original Size:** 208787 bytes

## Results

| Setting | k | Window | Passes | Size | Reduction | File |
|---------|---|--------|--------|------|-----------|------|
| light | 6 | 3 | 1 | 3040 | +98.5% | synthetic_light_processed.png |
| medium | 8 | 5 | 2 | 4368 | +97.9% | synthetic_medium_processed.png |
| heavy | 12 | 7 | 3 | 5517 | +97.4% | synthetic_heavy_processed.png |
| extreme | 16 | 7 | 4 | 4632 | +97.8% | synthetic_extreme_processed.png |

## Observations

- Higher k values = more aggressive color reduction
- Larger windows = stronger spatial smoothing
- More passes = additional noise reduction iterations
- Synthetic test validates noise reduction effectiveness
