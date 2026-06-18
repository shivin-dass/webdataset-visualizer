# WebDataset Visualizer

A standalone web-based visualization tool for exploring WebDataset samples stored in S3 or locally. Supports multiple dataset types including robotics, video captions, image captions, and visual question answering (VQA).

![WebDataset Visualizer](https://img.shields.io/badge/python-3.8%2B-blue)
![License](https://img.shields.io/badge/license-MIT-green)

## Features

- 🔍 **Dataset Discovery**: Automatically discover datasets in S3 buckets
- 📊 **Multi-Modal Visualization**: View images, videos, text, actions, and proprioceptive data
- 🤖 **Robotics Support**: Specialized visualizations for robot action and state data
- 📈 **Action Plotting**: Interactive plots for action trajectories and proprioception
- 🎲 **Random Sampling**: Browse random samples from large datasets
- 📝 **Metadata Viewer**: Inspect JSON/YAML metadata files within samples
- ⚡ **Scalable**: Efficiently handle large datasets with shard subsampling

## Supported Dataset Types

- **Robotics**: Vision-language-action datasets with robot observations and actions
- **Video Caption**: Video sequences with captions/descriptions
- **Image Caption**: Image-caption pairs
- **VQA**: Visual question answering datasets

## Installation

### Prerequisites

- Python 3.8 or higher
- AWS CLI configured with S3 access (if using S3 datasets)

### Setup

1. Clone or download this repository:
```bash
git clone <repo-url>
cd webdataset-visualizer
```

2. Create a virtual environment (recommended):
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. Install dependencies:
```bash
pip install -r requirements.txt
```

4. Configure AWS credentials (if using S3):
```bash
aws configure
# Enter your AWS Access Key ID, Secret Access Key, and default region
```

## Usage

### Basic Usage

Start the web app:
```bash
python app.py
```

Then open your browser to `http://localhost:7860`

### Command Line Options

```bash
# Specify a default S3 bucket
python app.py --bucket s3://your-bucket/path/to/datasets

# Change the port
python app.py --port 8080

# Create a public share link (via Gradio)
python app.py --share

# Limit shards for faster loading of large datasets
python app.py --max-shards 500
```

### Using the Web Interface

1. **Enter S3 Path**: Input your S3 bucket path (e.g., `s3://my-bucket/datasets/`)
2. **Discover Datasets**: Click "🔍 Discover Datasets" to list available datasets
3. **Select Dataset**: Choose a dataset from the dropdown
4. **Load Dataset**: Click "📂 Load Dataset" to load the dataset metadata
5. **Sample Data**: Click "🎲 Sample Random Data" to visualize a random sample

### Tabs Overview

- **📋 Overview**: Summary of the sample including keys, shapes, and counts
- **🖼️ Images**: Gallery view of all images in the sample
- **💬 Text & Instructions**: Captions, instructions, or text content
- **🤖 Actions**: Plots of action trajectories (for robotics datasets)
- **📍 Proprioception**: Plots of robot proprioceptive states (for robotics datasets)
- **📝 Raw Metadata**: View raw JSON/YAML metadata files in the sample

## Dataset Format

This visualizer works with WebDataset format, which stores data in tar archives. Each sample in the dataset is identified by a key and contains multiple files:

```
dataset_name/
├── manifest.jsonl                 # Optional: shard metadata
├── shard_00000000.tar
│   ├── sample1_image0.jpg
│   ├── sample1_image1.jpg
│   ├── sample1_caption.json
│   ├── sample1_actions.npz
│   ├── sample2_...
```

### Supported File Extensions

- Images: `.jpg`, `.png`, `.jpeg`
- Text: `.txt`, `.json`, `.jsonl`
- Arrays: `.npz`, `.npy`
- Metadata: `.json`, `.yaml`, `.yml`

## Performance Tips

### Large Datasets

For datasets with thousands of shards, use the `--max-shards` parameter to randomly sample a subset:

```bash
python app.py --max-shards 1000
```

Or adjust it in the UI using the "Max Shards" field before loading.

### S3 Access

- Ensure your AWS credentials are configured properly
- Use IAM roles when running on EC2 for better security
- Consider using S3 bucket policies to restrict access

## Architecture

### Core Components

- **`app.py`**: Gradio web interface and main application logic
- **`dataset_loader.py`**: WebDataset loading and S3 integration
- **`visualizers.py`**: Specialized visualizers for different dataset types
- **`lowdim_extractor.py`**: Utilities for extracting robot action/state data

### Dependencies

- **gradio**: Web UI framework
- **webdataset**: Dataset loading and streaming
- **matplotlib**: Plotting action trajectories
- **fsspec/s3fs**: S3 filesystem access
- **numpy/PIL**: Image and array processing

## Troubleshooting

### Common Issues

**Problem**: `AWS credentials not found`
```bash
# Solution: Configure AWS CLI
aws configure
```

**Problem**: `No samples found in dataset`
- Check that the S3 path is correct
- Verify the dataset contains `.tar` files
- Ensure your AWS credentials have read permissions

**Problem**: `Module not found` errors
```bash
# Solution: Reinstall dependencies
pip install -r requirements.txt
```

**Problem**: Images not displaying
- Verify the dataset uses standard image formats (`.jpg`, `.png`)
- Check that images are properly encoded in the tar files

**Problem**: Slow loading for large datasets
- Reduce `max_shards` parameter
- Use faster S3 instance types (if running on EC2)

## Examples

### Robotics Dataset
```bash
python app.py --bucket s3://robotics-datasets/droid_100/
```

### Image Caption Dataset
```bash
python app.py --bucket s3://vision-datasets/coco/
```

### Custom Port and Share
```bash
python app.py --port 8888 --share
```

## License

MIT License

## Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

## Support

For issues and questions:
- Open an issue on GitHub
- Check existing issues for solutions

## Changelog

### v1.0.0
- Initial release
- Support for robotics, video, image-caption, and VQA datasets
- S3 and local filesystem support
- Interactive web interface
- Action and proprioception plotting
- Metadata viewer
