# Dataset Directory

Place your sign language training data here. Each sub-folder represents one sign label.

## Expected Structure

```
dataset/
├── A/
│   ├── 0000.npy
│   ├── 0001.npy
│   └── ...
├── B/
│   └── ...
├── hello/
│   └── ...
```

Each `.npy` file contains a numpy array of shape `(SEQUENCE_LENGTH, 63)`:
- `SEQUENCE_LENGTH` = 30 frames (configurable in `config.py`)
- `63` = 21 hand landmarks × 3 coordinates (x, y, z), normalised relative to wrist

## How to Collect Data

```bash
python scripts/collect_data.py --label "A" --samples 100
python scripts/collect_data.py --label "hello" --samples 100
# repeat for each sign
```

## Recommended Public Datasets

| Dataset | Signs | Link |
|---------|-------|------|
| ASL Alphabet (Kaggle) | 29 letters | https://www.kaggle.com/grassknoted/asl-alphabet |
| WLASL | 2000+ ASL words | https://dxli94.github.io/WLASL/ |
| MS-ASL | 1000 ASL words | https://www.microsoft.com/en-us/research/project/ms-asl/ |
