# Distribution Guide

This guide explains how to share the WebDataset Visualizer with others.

## Package Contents

```
webdataset-visualizer/
├── app.py                 # Main Gradio application
├── dataset_loader.py      # WebDataset loading from S3/local
├── visualizers.py         # Dataset-specific visualizers
├── lowdim_extractor.py    # Robotics lowdim data utilities
├── requirements.txt       # Python dependencies
├── setup.sh              # Automated setup script
├── test_imports.py       # Dependency verification
├── README.md             # Full documentation
├── QUICKSTART.md         # 5-minute getting started guide
├── LICENSE               # MIT License
└── .gitignore           # Git ignore rules
```

## Distribution Methods

### Method 1: GitHub Repository (Recommended)

1. Create a GitHub repository:
```bash
cd webdataset-visualizer
git init
git add .
git commit -m "Initial commit: WebDataset Visualizer"
git remote add origin <your-repo-url>
git push -u origin main
```

2. Share the repository URL with others

3. Recipients can clone and run:
```bash
git clone <repo-url>
cd webdataset-visualizer
./setup.sh
source venv/bin/activate
python app.py
```

### Method 2: ZIP Archive

1. Create a ZIP file:
```bash
cd /home/shivindass/Desktop/bird
zip -r webdataset-visualizer.zip webdataset-visualizer/ -x "*/venv/*" "*/__pycache__/*" "*/.git/*"
```

2. Share `webdataset-visualizer.zip`

3. Recipients can extract and run:
```bash
unzip webdataset-visualizer.zip
cd webdataset-visualizer
./setup.sh
source venv/bin/activate
python app.py
```

### Method 3: Docker (Advanced)

Create a `Dockerfile`:
```dockerfile
FROM python:3.10-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

EXPOSE 7860

CMD ["python", "app.py"]
```

Build and distribute:
```bash
docker build -t webdataset-visualizer .
docker save webdataset-visualizer > webdataset-visualizer.tar
```

## Pre-Distribution Checklist

Before sharing, verify:

- [ ] `README.md` has correct information
- [ ] Example S3 paths are updated or genericized
- [ ] No sensitive credentials or paths in code
- [ ] `test_imports.py` runs successfully
- [ ] `setup.sh` works on a fresh environment
- [ ] `.gitignore` excludes unnecessary files
- [ ] LICENSE is appropriate for your use case

## Usage Documentation for Recipients

Point users to:

1. **Quick Start**: `QUICKSTART.md` - 5 minute setup
2. **Full Docs**: `README.md` - Complete reference
3. **Test Install**: Run `python test_imports.py`

## Requirements for Recipients

They will need:
- Python 3.8+
- AWS CLI (if using S3 datasets)
- S3 read permissions (if accessing private buckets)

## Support

When sharing, provide:
- Link to documentation (README.md, QUICKSTART.md)
- Example S3 paths or sample datasets (if applicable)
- Contact method for support/issues

## Customization

Recipients may want to customize:
- Default S3 bucket in `app.py` (line ~256)
- Default port (line ~372)
- Max shards default (line ~373)
- UI theme (line ~247)

## Security Notes

⚠️ **Important Security Considerations:**

1. **AWS Credentials**: Never include AWS credentials in the code
2. **S3 Access**: Ensure shared buckets have appropriate access policies
3. **Network**: Default server binds to `0.0.0.0` (all interfaces) - may want to restrict
4. **Share Links**: Gradio `--share` creates public URLs - use with caution

## Maintenance

When updating:
1. Update version in README.md
2. Document changes in a CHANGELOG.md
3. Tag releases if using git
4. Test on fresh environment before distributing

## License

This project uses the MIT License. See `LICENSE` file for details.

Recipients can freely use, modify, and distribute the software.

---

**Ready to share!** Choose your distribution method and send it out. 📦
