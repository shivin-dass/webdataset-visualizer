# Usage Examples

Real-world examples of using the WebDataset Visualizer.

## Example 1: Basic Usage with S3

```bash
# Start the visualizer
python app.py

# In the web UI:
# 1. Enter S3 path: s3://my-bucket/robotics-datasets/
# 2. Click "Discover Datasets"
# 3. Select a dataset from dropdown
# 4. Click "Load Dataset"
# 5. Click "Sample Random Data"
```

## Example 2: Pre-configured Bucket

```bash
# Start with a default bucket
python app.py --bucket s3://robotics-data/droid_100/

# The S3 path field will be pre-filled
# Just click "Discover Datasets" to start
```

## Example 3: Large Dataset with Shard Limiting

For datasets with 10,000+ shards:

```bash
# Limit to 500 random shards for faster loading
python app.py --max-shards 500 --bucket s3://huge-dataset/
```

Or adjust in the UI using the "Max Shards" field before loading.

## Example 4: Custom Port

```bash
# Run on port 8080 instead of default 7860
python app.py --port 8080

# Access at http://localhost:8080
```

## Example 5: Public Share Link

```bash
# Create a public Gradio share link
python app.py --share

# Output will include a public URL like:
# Running on public URL: https://abc123.gradio.live
```

⚠️ **Warning**: This creates a publicly accessible URL. Only use with non-sensitive data.

## Example 6: Exploring Robotics Datasets

For vision-language-action datasets:

1. Load a robotics dataset
2. Sample random data
3. Check the **Actions** tab for action trajectories
4. Check the **Proprioception** tab for robot states
5. View **Raw Metadata** for lowdim.npz structure

### Typical Robotics Sample Structure:
```
- image0.jpg (camera 1)
- image1.jpg (camera 2)
- caption.json (language instruction)
- lowdim.npz (actions + proprioception)
- metadata.json (scene info)
```

## Example 7: Image-Caption Datasets

For image-text pairs:

1. Load an image-caption dataset
2. Sample data
3. View images in the **Images** tab
4. Read captions in the **Text & Instructions** tab

### Typical Image-Caption Sample:
```
- image.jpg
- caption.txt or caption.json
- metadata.json (optional)
```

## Example 8: Video Datasets

For video-caption datasets:

1. Load a video dataset
2. Sample data
3. View video frames in the **Images** tab (shows up to 16 frames)
4. Read description in **Text & Instructions** tab

## Example 9: VQA Datasets

For visual question-answering:

1. Load a VQA dataset
2. Sample data
3. View image(s)
4. Read question and answer(s) in **Text & Instructions** tab

## Example 10: Inspecting Metadata

To understand dataset structure:

1. Load any dataset
2. Sample data
3. Go to **Raw Metadata** tab
4. Select a metadata file from the list
5. View the JSON structure

This is useful for:
- Understanding data format
- Debugging dataset issues
- Planning data processing pipelines

## Example 11: Local Dataset (Advanced)

For local tar files:

```bash
# Structure your data as:
# /path/to/dataset/
# ├── manifest.jsonl
# ├── shard_00000000.tar
# └── shard_00000001.tar

# Modify dataset_loader.py to support local paths
# Or use file:// protocol if supported
```

## Example 12: Multiple Datasets Comparison

To compare datasets:

1. Load first dataset → Sample data → Take notes
2. Click "Clear"
3. Load second dataset → Sample data → Compare

Or run multiple instances on different ports:
```bash
# Terminal 1
python app.py --port 7860 --bucket s3://dataset1/

# Terminal 2
python app.py --port 7861 --bucket s3://dataset2/
```

## Example 13: Debugging Dataset Issues

If samples look wrong:

1. Check **Dataset Keys and Shapes** info after loading
2. Sample several times to see if issue is consistent
3. View **Raw Metadata** to inspect file contents
4. Check S3 permissions if getting access errors

## Example 14: Working with Subsampled Datasets

For quick exploration without loading all shards:

```bash
# Load only 100 random shards
python app.py --max-shards 100

# Useful for:
# - Quick sanity checks
# - Fast iteration during dataset development
# - Working on slow connections
```

## Example 15: Development/Testing Mode

For local development:

```bash
# Install in development mode
pip install -e .

# Run with debug logging
python app.py --bucket s3://test-dataset/ 2>&1 | tee visualizer.log

# Check logs for errors
tail -f visualizer.log
```

## Common Workflows

### Workflow 1: New Dataset Exploration
```
1. Load dataset with max_shards=100
2. Sample 5-10 times to understand variety
3. Check all tabs to see what data is available
4. Inspect raw metadata to understand structure
5. If looks good, reload with max_shards=1000 for more thorough review
```

### Workflow 2: Dataset Quality Check
```
1. Load full dataset (or large shard sample)
2. Sample 20-30 times
3. Look for:
   - Missing images
   - Corrupted files
   - Incorrect shapes
   - Mislabeled data
4. Document issues found
```

### Workflow 3: Dataset Documentation
```
1. Load dataset
2. Sample a representative example
3. Screenshot each tab
4. Export metadata structure
5. Use for dataset documentation
```

## Tips & Tricks

### Keyboard Shortcuts (Browser)
- `F5`: Refresh page (re-initializes state)
- `Ctrl+0`: Reset zoom
- `Ctrl+F`: Search in current tab

### Performance
- Use `max_shards` for faster loading
- Close unused browser tabs
- Monitor network bandwidth for S3 downloads

### Troubleshooting
- If stuck loading, refresh the page
- Check browser console (F12) for JavaScript errors
- Verify S3 credentials with: `aws s3 ls <bucket-path>`

## Need More Help?

See:
- [README.md](README.md) - Full documentation
- [QUICKSTART.md](QUICKSTART.md) - Setup guide
- [DISTRIBUTION.md](DISTRIBUTION.md) - Sharing guide
