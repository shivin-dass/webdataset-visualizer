"""Dataset loading utilities for WebDataset visualization."""

import json
import logging
import random
import os

import fsspec
import webdataset as wds

logger = logging.getLogger(__name__)


def list_directory(dir_path):
    """List files/directories in a path (supports S3 and local)."""
    if dir_path.startswith("s3"):
        fs, path = fsspec.core.url_to_fs(dir_path)
        try:
            entries = fs.ls(path, detail=False)
            # Extract just the basename from full paths
            items = []
            for entry in entries:
                basename = entry.split("/")[-1]
                if basename:
                    items.append(basename)
            return items
        except Exception as e:
            raise RuntimeError(f"Failed to list S3 directory: {str(e)}") from e
    return os.listdir(dir_path)


class DatasetLoader:
    """Load and sample from WebDataset shards on S3."""

    def __init__(self, s3_path, max_shards=None):
        """
        Initialize the dataset loader.

        Args:
            s3_path: S3 path to the dataset (e.g., s3://bucket/path/to/dataset)
            max_shards: Maximum number of shards to load (randomly sampled). None = load all.
                       Useful for large datasets to speed up loading.
        """
        self.s3_path = s3_path.rstrip("/")
        self.shard_urls = []
        self.manifest = None
        self.max_shards = max_shards
        self.total_shards = 0  # Track total before subsampling

    def discover_datasets(self):
        """
        Discover sub-datasets in the S3 path.

        Returns:
            List of dataset names/paths found
        """
        try:
            # List all directories in the S3 path
            subdirs = list_directory(self.s3_path)

            # Filter for directories that contain manifest.jsonl or .tar files
            # Also check for 'shards/' subdirectory pattern (e.g., video_caption datasets)
            datasets = []
            for item in subdirs:
                # Skip files (items with common file extensions)
                item_name = item.rstrip("/")
                if any(item_name.endswith(ext) for ext in ['.json', '.jsonl', '.yaml', '.yml', '.tar', '.txt', '.md']):
                    continue

                # Check if it's a directory by trying to list it
                try:
                    subpath = f"{self.s3_path}/{item_name}"
                    subfiles = list_directory(subpath)
                    # Check for manifest or tar files directly
                    if any("manifest.jsonl" in f or f.endswith(".tar") for f in subfiles):
                        datasets.append(item_name)
                    # Check for 'shards/' subdirectory
                    elif any(f.rstrip("/") == "shards" for f in subfiles):
                        datasets.append(item_name)
                except Exception as e:
                    # If listing fails, it might not be a directory or file
                    logger.debug(f"Could not list {item}: {e}")
                    pass

            # If no subdirectories found, check current directory
            if not datasets:
                files = list_directory(self.s3_path)
                if any("manifest.jsonl" in f or f.endswith(".tar") for f in files):
                    datasets = ["."]  # Current directory

            return sorted(datasets)

        except Exception as e:
            logger.error(f"Error discovering datasets: {e}")
            return ["."]

    def load(self):
        """Load the dataset by reading manifest or discovering shards."""
        # Check if there's a 'shards/' subdirectory (e.g., video_caption datasets)
        shards_path = None
        try:
            files = list_directory(self.s3_path)
            if any(f.rstrip("/") == "shards" for f in files):
                shards_path = f"{self.s3_path}/shards"
                logger.info(f"Found shards/ subdirectory, using {shards_path}")
        except:
            pass

        # Use shards_path if found, otherwise use s3_path directly
        search_path = shards_path if shards_path else self.s3_path

        # Try to load manifest first
        manifest_path = f"{search_path}/manifest.jsonl"
        try:
            of = fsspec.open(manifest_path, "rb")
            with of as f:
                content = f.read().decode("utf-8")
                lines = content.strip().split("\n")
                self.manifest = [json.loads(line) for line in lines if line.strip()]

            # Build shard URLs from manifest
            # Shard paths in manifest are relative to search_path and need .tar extension
            all_shard_urls = [
                f"{search_path}/{entry['shard']}.tar"
                for entry in self.manifest
            ]
            self.total_shards = len(all_shard_urls)

            # Subsample if max_shards is set
            if self.max_shards and self.total_shards > self.max_shards:
                self.shard_urls = random.sample(all_shard_urls, self.max_shards)
                logger.info(f"Loaded {len(self.shard_urls)} shards (randomly sampled from {self.total_shards} total)")
            else:
                self.shard_urls = all_shard_urls
                logger.info(f"Loaded {len(self.shard_urls)} shards from manifest")

        except Exception as e:
            logger.warning(f"Could not load manifest: {e}. Discovering shards...")

            # Fallback: discover tar files directly
            try:
                files = list_directory(search_path)
                all_shard_urls = [
                    f"{search_path}/{f}"
                    for f in files
                    if f.endswith(".tar")
                ]
                self.total_shards = len(all_shard_urls)

                # Subsample if max_shards is set
                if self.max_shards and self.total_shards > self.max_shards:
                    self.shard_urls = random.sample(all_shard_urls, self.max_shards)
                    logger.info(f"Discovered {len(self.shard_urls)} tar files (randomly sampled from {self.total_shards} total)")
                else:
                    self.shard_urls = all_shard_urls
                    logger.info(f"Discovered {len(self.shard_urls)} tar files")

            except Exception as e2:
                logger.error(f"Could not discover shards: {e2}")
                raise ValueError(f"Could not load dataset from {self.s3_path}")

        if not self.shard_urls:
            raise ValueError(f"No shards found in {self.s3_path}")

    def get_random_sample(self):
        """
        Get a random sample from a random shard.

        Returns:
            Dictionary containing the sample data
        """
        if not self.shard_urls:
            return None

        # Pick a random shard
        shard_url = random.choice(self.shard_urls)

        try:
            # Create a WebDataset pipeline for this shard with S3 pipe support
            # Use pipe: prefix to stream from S3
            pipe_url = f"pipe:aws s3 cp {shard_url} -"
            dataset = wds.WebDataset(pipe_url, shardshuffle=False).decode("pilrgb", handler=wds.warn_and_continue)

            # Collect all samples from the shard (limited to avoid memory issues)
            samples = []
            max_samples = 100  # Don't load too many samples

            for i, sample in enumerate(dataset):
                if i >= max_samples:
                    break
                samples.append(sample)

            if not samples:
                logger.warning(f"No samples found in shard {shard_url}")
                return None

            # Return a random sample
            return random.choice(samples)

        except Exception as e:
            logger.error(f"Error reading shard {shard_url}: {e}")
            return None

    def get_sample_by_key(self, key):
        """
        Get a specific sample by its __key__.

        Args:
            key: The sample key to retrieve

        Returns:
            Dictionary containing the sample data
        """
        for shard_url in self.shard_urls:
            try:
                pipe_url = f"pipe:aws s3 cp {shard_url} -"
                dataset = wds.WebDataset(pipe_url, shardshuffle=False).decode("pilrgb", handler=wds.warn_and_continue)

                for sample in dataset:
                    if sample.get("__key__") == key:
                        return sample

            except Exception as e:
                logger.error(f"Error reading shard {shard_url}: {e}")
                continue

        return None

    def iterate_samples(self, max_samples=10):
        """
        Iterate through samples from the dataset.

        Args:
            max_samples: Maximum number of samples to yield

        Yields:
            Sample dictionaries
        """
        count = 0
        for shard_url in self.shard_urls:
            if count >= max_samples:
                break

            try:
                pipe_url = f"pipe:aws s3 cp {shard_url} -"
                dataset = wds.WebDataset(pipe_url, shardshuffle=False).decode("pilrgb", handler=wds.warn_and_continue)

                for sample in dataset:
                    yield sample
                    count += 1
                    if count >= max_samples:
                        break

            except Exception as e:
                logger.error(f"Error reading shard {shard_url}: {e}")
                continue
