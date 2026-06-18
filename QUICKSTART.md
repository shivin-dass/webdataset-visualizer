# Quick Start Guide

Get up and running with WebDataset Visualizer in 5 minutes.

## Step 1: Prerequisites

Ensure you have:
- Python 3.8 or higher: `python3 --version`
- pip package manager: `pip --version`
- AWS CLI (for S3 datasets): `aws --version`

## Step 2: Install

**Option A: Using the setup script (recommended)**
```bash
./setup.sh
source venv/bin/activate
```

**Option B: Manual installation**
```bash
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt
```

## Step 3: Configure AWS (if using S3)

```bash
aws configure
```
Enter your:
- AWS Access Key ID
- AWS Secret Access Key
- Default region (e.g., `us-west-2`)
- Output format (press Enter for default)

## Step 4: Test Installation

```bash
python test_imports.py
```

If all checks pass (✓), you're ready to go!

## Step 5: Run the Visualizer

```bash
python app.py
```

Open your browser to: **http://localhost:7860**

## Step 6: Visualize Your Data

1. **Enter S3 path** in the text box (e.g., `s3://my-bucket/datasets/`)
2. Click **"🔍 Discover Datasets"** to list available datasets
3. Select a dataset from the dropdown
4. Click **"📂 Load Dataset"**
5. Click **"🎲 Sample Random Data"** to view a random sample

## Common Commands

```bash
# Start with a specific bucket
python app.py --bucket s3://your-bucket/path/

# Use a different port
python app.py --port 8080

# Create a public share link
python app.py --share

# Limit shards for faster loading
python app.py --max-shards 500
```

## Troubleshooting

**Can't connect to S3?**
- Run `aws s3 ls` to test your credentials
- Check your AWS region matches your bucket's region

**Module not found errors?**
```bash
pip install -r requirements.txt
```

**Port already in use?**
```bash
python app.py --port 8080
```

## Next Steps

- Read the full [README.md](README.md) for detailed documentation
- Explore different dataset types (robotics, video, image-caption, VQA)
- Check the **Raw Metadata** tab to inspect sample structure
- Use the **Actions** and **Proprioception** tabs for robotics datasets

## Need Help?

- Check the [README.md](README.md) for detailed documentation
- Review common issues in the Troubleshooting section
- Open an issue on GitHub

---

**Happy Visualizing! 🎉**
