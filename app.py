#!/usr/bin/env python3
"""
WebDataset Visualizer

A Gradio-based web application for visualizing WebDataset samples from S3.
Supports robotics, video, image-caption, and VQA datasets.

Usage:
    python app.py --bucket s3://your-bucket/path/to/datasets

    OR from within the app, provide the S3 path in the UI.
"""

import argparse
import json
import logging
import random
from pathlib import Path

import gradio as gr
import matplotlib.pyplot as plt
import numpy as np
from PIL import Image

from dataset_loader import DatasetLoader
from visualizers import (
    RoboticsVisualizer,
    VideoCaptionVisualizer,
    ImageCaptionVisualizer,
    VQAVisualizer,
)

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class DatasetVisualizerApp:
    """Main application class for dataset visualization."""

    def __init__(self, max_shards=1000):
        self.loader = None
        self.current_sample = None
        self.metadata_files = {}  # Store parsed metadata files
        self.max_shards = max_shards  # Maximum shards to load for large datasets
        self.visualizers = {
            "robotics": RoboticsVisualizer(),
            "video_caption": VideoCaptionVisualizer(),
            "image_caption": ImageCaptionVisualizer(),
            "vqa": VQAVisualizer(),
        }

    def list_datasets(self, s3_path):
        """List available datasets in the S3 path."""
        try:
            loader = DatasetLoader(s3_path)
            datasets = loader.discover_datasets()
            return gr.update(choices=datasets, value=datasets[0] if datasets else None)
        except Exception as e:
            logger.error(f"Error listing datasets: {e}")
            return gr.update(choices=[], value=None)

    def load_dataset(self, s3_path, dataset_name, max_shards=None):
        """Load the selected dataset."""
        try:
            # Handle dataset_name: None, empty, or "." means use s3_path directly
            if not dataset_name or dataset_name == ".":
                full_path = s3_path
            else:
                full_path = f"{s3_path.rstrip('/')}/{dataset_name}"
            # Use provided max_shards or fall back to instance default
            shards_limit = int(max_shards) if max_shards is not None else self.max_shards
            self.loader = DatasetLoader(full_path, max_shards=shards_limit)
            self.loader.load()

            # Get sample to detect dataset type
            sample = self.loader.get_random_sample()
            if sample is None:
                return "❌ No samples found in dataset", ""

            dataset_type = self._detect_dataset_type(sample)
            info = f"✅ Dataset loaded: {full_path}\n"
            info += f"📊 Dataset type: {dataset_type}\n"
            if self.loader.total_shards > len(self.loader.shard_urls):
                info += f"🔢 Shards: {len(self.loader.shard_urls):,} (sampled from {self.loader.total_shards:,} total)\n"
                info += f"📈 Estimated samples: ~{len(self.loader.shard_urls) * 100:,}\n"
            else:
                info += f"🔢 Shards: {len(self.loader.shard_urls):,}\n"
                info += f"📈 Estimated samples: ~{len(self.loader.shard_urls) * 100:,}\n"

            # Get keys and shapes
            keys_info = self._get_keys_info(sample)

            return info, keys_info

        except Exception as e:
            logger.error(f"Error loading dataset: {e}")
            import traceback
            return f"❌ Error: {e}\n{traceback.format_exc()}", ""

    def _detect_dataset_type(self, sample):
        """Detect the type of dataset based on keys."""
        keys = set(sample.keys())

        # Check for robotics data
        if any("action" in k.lower() or "lowdim" in k for k in keys):
            return "robotics"

        # Check for video data
        if any("video" in k.lower() or k.endswith(".mp4") for k in keys):
            return "video_caption"

        # Check for VQA
        if "question" in keys or any("qa" in k.lower() for k in keys):
            return "vqa"

        # Default to image-caption
        if any(k.endswith((".jpg", ".png")) for k in keys):
            return "image_caption"

        return "unknown"

    def _get_keys_info(self, sample):
        """Get information about keys and shapes in the sample."""
        info_lines = ["## Dataset Keys and Shapes\n"]

        for key, value in sorted(sample.items()):
            if isinstance(value, np.ndarray):
                info_lines.append(f"- **{key}**: `{value.dtype}` shape `{value.shape}`")
            elif isinstance(value, (list, tuple)):
                info_lines.append(f"- **{key}**: `{type(value).__name__}` length `{len(value)}`")
            elif isinstance(value, (str, bytes)):
                val_str = str(value)[:100] + "..." if len(str(value)) > 100 else str(value)
                info_lines.append(f"- **{key}**: `{type(value).__name__}` = `{val_str}`")
            else:
                info_lines.append(f"- **{key}**: `{type(value).__name__}`")

        return "\n".join(info_lines)

    def visualize_sample(self):
        """Visualize a random sample from the loaded dataset."""
        if self.loader is None:
            return self._empty_visualization("⚠️ Please load a dataset first")

        try:
            # Get random sample
            sample = self.loader.get_random_sample()
            if sample is None:
                return self._empty_visualization("❌ No samples found")

            self.current_sample = sample

            # Extract metadata files
            self._extract_metadata_files(sample)

            # Extract lowdim data if present
            from lowdim_extractor import extract_lowdim_info, get_lowdim_stats
            lowdim_info = extract_lowdim_info(sample)
            lowdim_stats = get_lowdim_stats(lowdim_info) if lowdim_info["has_lowdim"] else ""

            # Detect type and visualize
            dataset_type = self._detect_dataset_type(sample)
            visualizer = self.visualizers.get(dataset_type, self.visualizers["image_caption"])

            result = visualizer.visualize(sample)

            # Add metadata files list to result
            result["metadata_files"] = list(self.metadata_files.keys())

            # Add lowdim stats to overview if present
            if lowdim_stats:
                result["overview"] = result.get("overview", "") + "\n\n" + lowdim_stats

            return result

        except Exception as e:
            logger.error(f"Error visualizing sample: {e}")
            import traceback
            return self._empty_visualization(f"❌ Error: {e}\n{traceback.format_exc()}")

    def _extract_metadata_files(self, sample):
        """Extract all JSON/YAML files and lowdim.npz from the sample."""
        self.metadata_files = {}

        for key, value in sample.items():
            # Check if the key looks like a JSON/YAML file or lowdim.npz
            if key.endswith(('.json', '.jsonl', '.yaml', '.yml')) or key == 'lowdim.npz':
                try:
                    if key == 'lowdim.npz' and isinstance(value, dict):
                        # Special handling for lowdim.npz - show summary of keys and shapes
                        lowdim_summary = {}
                        for npz_key, npz_value in value.items():
                            if hasattr(npz_value, 'shape'):
                                lowdim_summary[npz_key] = {
                                    "shape": list(npz_value.shape),
                                    "dtype": str(npz_value.dtype),
                                    "min": float(npz_value.min()) if npz_value.size > 0 else None,
                                    "max": float(npz_value.max()) if npz_value.size > 0 else None,
                                }
                            else:
                                lowdim_summary[npz_key] = {"type": str(type(npz_value))}
                        self.metadata_files[key] = lowdim_summary
                    elif isinstance(value, (dict, list)):
                        # Already parsed
                        self.metadata_files[key] = value
                    elif isinstance(value, str):
                        # Try to parse as JSON
                        try:
                            self.metadata_files[key] = json.loads(value)
                        except:
                            # If parsing fails, store as string
                            self.metadata_files[key] = {"raw_content": value}
                    elif isinstance(value, bytes):
                        # Try to decode and parse
                        try:
                            decoded = value.decode('utf-8')
                            self.metadata_files[key] = json.loads(decoded)
                        except:
                            self.metadata_files[key] = {"raw_content": value.decode('utf-8', errors='replace')}
                except Exception as e:
                    logger.debug(f"Could not parse {key}: {e}")
                    self.metadata_files[key] = {"error": str(e)}

    def get_metadata_file_content(self, filename):
        """Get the content of a specific metadata file."""
        return self.metadata_files.get(filename, {"error": "File not found"})

    def _empty_visualization(self, message):
        """Return empty visualization with message."""
        return {
            "overview": message,
            "images": None,
            "text": "",
            "actions": None,
            "proprioception": None,
            "metadata_files": [],
            "metadata_content": {},
        }


def build_interface():
    """Build the Gradio interface."""
    app = DatasetVisualizerApp()

    with gr.Blocks(title="WebDataset Visualizer", theme=gr.themes.Soft()) as demo:
        gr.Markdown("# 🔬 WebDataset Visualizer")
        gr.Markdown("Visualize WebDataset samples from S3 buckets")

        with gr.Row():
            with gr.Column(scale=3):
                s3_path_input = gr.Textbox(
                    label="S3 Path",
                    placeholder="s3://your-bucket/path/to/datasets",
                    value="",
                )
            with gr.Column(scale=1):
                list_datasets_btn = gr.Button("🔍 Discover Datasets", variant="secondary")

        with gr.Row():
            with gr.Column(scale=3):
                dataset_dropdown = gr.Dropdown(
                    label="Select Dataset",
                    choices=[],
                    interactive=True,
                )
            with gr.Column(scale=1):
                max_shards_input = gr.Number(
                    label="Max Shards (for large datasets)",
                    value=1000,
                    minimum=10,
                    maximum=100000,
                    step=100,
                    info="Randomly sample this many shards for faster loading",
                )
            with gr.Column(scale=1):
                with gr.Row():
                    load_dataset_btn = gr.Button("📂 Load Dataset", variant="primary")
                    clear_dataset_btn = gr.Button("🗑️ Clear", variant="secondary", scale=0)

        dataset_info = gr.Textbox(label="Dataset Info", lines=4, interactive=False)
        keys_info = gr.Markdown(label="Keys Information")

        gr.Markdown("---")
        gr.Markdown("## 📊 Sample Visualization")

        resample_btn = gr.Button("🎲 Sample Random Data", variant="primary", size="lg")

        with gr.Tabs() as tabs:
            with gr.TabItem("📋 Overview"):
                overview_text = gr.Textbox(label="Sample Overview", lines=5, interactive=False)

            with gr.TabItem("🖼️ Images"):
                images_gallery = gr.Gallery(
                    label="Images",
                    columns=3,
                    height="auto",
                    object_fit="scale-down",
                )

            with gr.TabItem("💬 Text & Instructions"):
                text_display = gr.Textbox(label="Text Content", lines=10, interactive=False)

            with gr.TabItem("🤖 Actions"):
                actions_plot = gr.Plot(label="Action Trajectories")

            with gr.TabItem("📍 Proprioception"):
                proprio_plot = gr.Plot(label="Proprioceptive States")

            with gr.TabItem("📝 Raw Metadata"):
                with gr.Row():
                    with gr.Column(scale=1):
                        metadata_files_list = gr.Radio(
                            label="JSON/YAML Files in Sample",
                            choices=[],
                            interactive=True,
                        )
                    with gr.Column(scale=2):
                        metadata_content = gr.JSON(label="File Content", value={})

        # Wire up callbacks
        list_datasets_btn.click(
            fn=app.list_datasets,
            inputs=[s3_path_input],
            outputs=[dataset_dropdown],
        )

        load_dataset_btn.click(
            fn=app.load_dataset,
            inputs=[s3_path_input, dataset_dropdown, max_shards_input],
            outputs=[dataset_info, keys_info],
        )

        clear_dataset_btn.click(
            fn=lambda: (gr.update(value=None, choices=[]), "", ""),
            outputs=[dataset_dropdown, dataset_info, keys_info],
        )

        def update_visualization():
            result = app.visualize_sample()
            metadata_files = result.get("metadata_files", [])
            return (
                result.get("overview", ""),
                result.get("images", None),
                result.get("text", ""),
                result.get("actions", None),
                result.get("proprioception", None),
                gr.update(choices=metadata_files, value=metadata_files[0] if metadata_files else None),
                {},
            )

        resample_btn.click(
            fn=update_visualization,
            outputs=[overview_text, images_gallery, text_display, actions_plot, proprio_plot, metadata_files_list, metadata_content],
        )

        # Wire up metadata file selection
        metadata_files_list.change(
            fn=app.get_metadata_file_content,
            inputs=[metadata_files_list],
            outputs=[metadata_content],
        )

    return demo


def main():
    parser = argparse.ArgumentParser(description="WebDataset Visualizer")
    parser.add_argument("--bucket", type=str, help="S3 bucket path to visualize")
    parser.add_argument("--port", type=int, default=7860, help="Port to run the server on")
    parser.add_argument("--share", action="store_true", help="Create a public share link")
    parser.add_argument("--max-shards", type=int, default=1000,
                        help="Maximum number of shards to load (randomly sampled for large datasets)")

    args = parser.parse_args()

    demo = build_interface()

    logger.info(f"Starting WebDataset Visualizer on port {args.port}")
    logger.info(f"Max shards per dataset: {args.max_shards} (speeds up loading for large datasets)")
    if args.bucket:
        logger.info(f"Default bucket: {args.bucket}")

    demo.launch(
        server_name="0.0.0.0",
        server_port=args.port,
        share=args.share,
    )


if __name__ == "__main__":
    main()
