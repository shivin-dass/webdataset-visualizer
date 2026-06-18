"""Visualizer classes for different dataset types."""

import io
import json
import logging
from abc import ABC, abstractmethod

import matplotlib.pyplot as plt
import numpy as np
from PIL import Image

logger = logging.getLogger(__name__)


class BaseVisualizer(ABC):
    """Base class for dataset visualizers."""

    @abstractmethod
    def visualize(self, sample):
        """
        Visualize a sample.

        Args:
            sample: Dictionary containing sample data

        Returns:
            Dictionary with visualization components:
                - overview: Text overview
                - images: List of PIL Images
                - text: Text content
                - actions: Matplotlib figure for actions
                - proprioception: Matplotlib figure for proprioception
                - metadata: JSON metadata
        """
        pass

    def _extract_images(self, sample):
        """Extract all images from the sample."""
        images = []
        image_keys = []
        image_shapes = []

        for key, value in sample.items():
            if key.endswith((".jpg", ".png", ".jpeg")) or isinstance(value, Image.Image):
                if isinstance(value, Image.Image):
                    images.append(value)
                    image_keys.append(key)
                    image_shapes.append(f"{value.size[1]}×{value.size[0]}×{len(value.getbands())}")
                elif isinstance(value, np.ndarray):
                    # Convert numpy array to PIL Image
                    if value.dtype == np.uint8 and len(value.shape) in [2, 3]:
                        images.append(Image.fromarray(value))
                        image_keys.append(key)
                        image_shapes.append(f"{value.shape}")

        return images, image_keys, image_shapes

    def _create_plot(self, data_dict, title, ylabel="Value", figsize=(12, 8)):
        """Create a matplotlib plot for time series data."""
        if not data_dict:
            return None

        fig, axes = plt.subplots(len(data_dict), 1, figsize=figsize, squeeze=False)
        fig.suptitle(title, fontsize=14, fontweight="bold")

        for idx, (key, values) in enumerate(data_dict.items()):
            ax = axes[idx, 0]

            if isinstance(values, np.ndarray):
                if values.ndim == 1:
                    ax.plot(values, linewidth=2)
                    ax.set_ylabel(key, fontsize=10)
                elif values.ndim == 2:
                    # Plot each dimension
                    for dim in range(values.shape[1]):
                        ax.plot(values[:, dim], label=f"dim_{dim}", alpha=0.7)
                    ax.set_ylabel(key, fontsize=10)
                    ax.legend(loc="upper right", fontsize=8)

                ax.grid(True, alpha=0.3)
                ax.set_xlabel("Timestep")

        plt.tight_layout()
        return fig


class RoboticsVisualizer(BaseVisualizer):
    """Visualizer for robotics datasets."""

    def visualize(self, sample):
        """Visualize a robotics sample."""
        # Extract images
        images, image_keys, image_shapes = self._extract_images(sample)

        # Build overview
        overview_lines = [
            f"**Sample Key:** `{sample.get('__key__', 'N/A')}`",
            f"**Number of Images:** {len(images)}",
            f"**Image Keys:** {', '.join(image_keys)}",
        ]

        # Add image shapes
        for key, shape in zip(image_keys, image_shapes):
            overview_lines.append(f"  - `{key}`: shape `{shape}`")

        # Extract text/instruction
        text_content = []
        for key in ["language_instruction", "instruction", "task", "caption"]:
            if key in sample:
                text_content.append(f"**{key}:** {sample[key]}")

        # Extract metadata
        metadata = {}
        for key in ["metadata", "meta", "__key__", "url"]:
            if key in sample:
                metadata[key] = str(sample[key]) if not isinstance(sample[key], dict) else sample[key]

        # Extract actions and proprioception
        actions_data = {}
        proprio_data = {}

        for key, value in sample.items():
            if isinstance(value, np.ndarray):
                if "action" in key.lower():
                    actions_data[key] = value
                elif "proprio" in key.lower() or "pose" in key.lower() or "state" in key.lower():
                    if "action" not in key.lower():  # Don't duplicate action data
                        proprio_data[key] = value

        # Handle lowdim data (common in robotics datasets)
        if "lowdim" in sample:
            lowdim = sample["lowdim"]
            if isinstance(lowdim, dict):
                for key, value in lowdim.items():
                    if isinstance(value, np.ndarray):
                        if "action" in key.lower():
                            actions_data[f"lowdim.{key}"] = value
                        else:
                            proprio_data[f"lowdim.{key}"] = value

        overview_lines.append(f"**Action Dimensions:** {len(actions_data)}")
        overview_lines.append(f"**Proprioception Dimensions:** {len(proprio_data)}")

        # Create plots
        actions_plot = self._create_plot(actions_data, "Action Trajectories", "Action Value")
        proprio_plot = self._create_plot(proprio_data, "Proprioceptive States", "State Value")

        return {
            "overview": "\n".join(overview_lines),
            "images": images if images else None,
            "text": "\n\n".join(text_content) if text_content else "No text content found",
            "actions": actions_plot,
            "proprioception": proprio_plot,
            "metadata": metadata,
        }


class VideoCaptionVisualizer(BaseVisualizer):
    """Visualizer for video-caption datasets."""

    def visualize(self, sample):
        """Visualize a video-caption sample."""
        # Extract video frames as images
        images, image_keys, image_shapes = self._extract_images(sample)

        # Check for video arrays
        for key, value in sample.items():
            if isinstance(value, np.ndarray) and value.ndim == 4:
                # Assume (T, H, W, C) format
                num_frames = min(value.shape[0], 16)  # Limit to 16 frames
                for i in range(num_frames):
                    frame = value[i]
                    if frame.dtype != np.uint8:
                        frame = (frame * 255).astype(np.uint8)
                    images.append(Image.fromarray(frame))
                    image_keys.append(f"{key}_frame_{i}")
                    image_shapes.append(f"{frame.shape}")

        # Extract captions
        text_content = []
        for key in ["caption", "text", "description", "language_instruction"]:
            if key in sample:
                text_content.append(f"**{key}:** {sample[key]}")

        # Build overview
        overview_lines = [
            f"**Sample Key:** `{sample.get('__key__', 'N/A')}`",
            f"**Number of Frames:** {len(images)}",
            f"**Frame Keys:** {', '.join(set(image_keys))}",
        ]

        # Add image shapes
        for key, shape in zip(image_keys, image_shapes):
            overview_lines.append(f"  - `{key}`: shape `{shape}`")

        metadata = {k: str(v) if not isinstance(v, dict) else v for k, v in sample.items() if k not in image_keys}

        return {
            "overview": "\n".join(overview_lines),
            "images": images if images else None,
            "text": "\n\n".join(text_content) if text_content else "No caption found",
            "actions": None,
            "proprioception": None,
            "metadata": metadata,
        }


class ImageCaptionVisualizer(BaseVisualizer):
    """Visualizer for image-caption datasets."""

    def visualize(self, sample):
        """Visualize an image-caption sample."""
        # Extract images
        images, image_keys, image_shapes = self._extract_images(sample)

        # Extract captions
        text_content = []
        for key in ["caption", "text", "txt", "description"]:
            if key in sample:
                value = sample[key]
                if isinstance(value, list):
                    for i, cap in enumerate(value):
                        text_content.append(f"**{key}[{i}]:** {cap}")
                else:
                    text_content.append(f"**{key}:** {value}")

        # Build overview
        overview_lines = [
            f"**Sample Key:** `{sample.get('__key__', 'N/A')}`",
            f"**Number of Images:** {len(images)}",
            f"**Image Keys:** {', '.join(image_keys)}",
            f"**Has Caption:** {'Yes' if text_content else 'No'}",
        ]

        # Add image shapes
        for key, shape in zip(image_keys, image_shapes):
            overview_lines.append(f"  - `{key}`: shape `{shape}`")

        metadata = {
            k: str(v) if not isinstance(v, (dict, list)) else v
            for k, v in sample.items()
            if k not in image_keys and not k.endswith((".jpg", ".png"))
        }

        return {
            "overview": "\n".join(overview_lines),
            "images": images if images else None,
            "text": "\n\n".join(text_content) if text_content else "No caption found",
            "actions": None,
            "proprioception": None,
            "metadata": metadata,
        }


class VQAVisualizer(BaseVisualizer):
    """Visualizer for Visual Question Answering datasets."""

    def visualize(self, sample):
        """Visualize a VQA sample."""
        # Extract images
        images, image_keys, image_shapes = self._extract_images(sample)

        # Extract Q&A pairs
        text_content = []
        for key in ["question", "q", "query"]:
            if key in sample:
                text_content.append(f"**Question:** {sample[key]}")
                break

        for key in ["answer", "a", "response"]:
            if key in sample:
                value = sample[key]
                if isinstance(value, list):
                    text_content.append(f"**Answers:** {', '.join(map(str, value))}")
                else:
                    text_content.append(f"**Answer:** {value}")
                break

        # Handle multiple choice
        if "choices" in sample or "options" in sample:
            choices_key = "choices" if "choices" in sample else "options"
            text_content.append(f"**{choices_key}:**")
            for i, choice in enumerate(sample[choices_key]):
                text_content.append(f"  {i+1}. {choice}")

        # Build overview
        overview_lines = [
            f"**Sample Key:** `{sample.get('__key__', 'N/A')}`",
            f"**Number of Images:** {len(images)}",
            f"**Has Question:** {'Yes' if any('question' in k.lower() or 'q' == k for k in sample) else 'No'}",
            f"**Has Answer:** {'Yes' if any('answer' in k.lower() or 'a' == k for k in sample) else 'No'}",
        ]

        # Add image shapes
        for key, shape in zip(image_keys, image_shapes):
            overview_lines.append(f"  - `{key}`: shape `{shape}`")

        metadata = {k: str(v) if not isinstance(v, dict) else v for k, v in sample.items() if k not in image_keys}

        return {
            "overview": "\n".join(overview_lines),
            "images": images if images else None,
            "text": "\n\n".join(text_content) if text_content else "No Q&A found",
            "actions": None,
            "proprioception": None,
            "metadata": metadata,
        }
