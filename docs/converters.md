# Converters

The `converters` subpackage converts X-ray diffraction detector images between formats.

## Installation

```bash
pip install 'gselib[converters]'
```

## CLI

All commands are available under `gselib convert`.

### Convert a single file

```bash
gselib convert --source hdf5 --target cbf --file scan001.h5
```

Output goes to `scaon001.cbf` alongside the source by default. For multi-frame stacks, frames are numbered: `scan001_001.cbf`, `scan001_002.cbf`, and so on.

### Specify an output location

```bash
# Output director
gselib convert --source hdf5 --target cbf --file scan001.h5 --output /data/cbf/

# Exact output file name (step is reused for multi-frame)
gselib convert --source hdf5 --target cbf --file scan001.h5 --output result.cbf
```

### Convert all files in a directory

```bash
gselib convert --source hdf5 --target cbf --file /data/raw/
```

All `.h5` and `.hdf5` files in the directory are converted. Output goes to `/data/raw/cbf/` unless `--output` is given.

### Adjust zero-padding width

```bash
# writes scan_00001.cbf, scan_00002.cbf, ...
gselib convert --source hdf5 --target cbf --file scan.h5 --width 5
```

Default width is 3

## Library

```python
from gselib.converters.cbf_converter import CBFConverter
from gselib.converters.formats import ConverterRegistry

# Convert a single file (HDF5 -> CBF)
CBFConverter().convert(
    directory="/data/raw",
    basename="scan001",
    source_format="hdf5",
    output_dir="/data/cbf",
)

# Convert all HDF5 files in a directory
CBFConverter().convert(
    directory="/data/raw",
    basename="*",
    source_format="hdf5",
    output_dir="/data/cbf",
)

# Control zero-padding for multi-frame output
CBFConverter().convert(
    directory="/data/raw",
    basename="scan001",
    source_format="hdf5",
    output_dir="/data/cbf",
    frame_number_width=5,  # scan001_00001.cbf, scan001_00002.cbf, ...
)

# Use the registry to look up a converter by target format name
converter = ConverterRegistry.get("cbf")
print(ConverterRegistry.supported_targets())  # ['cbf', 'tif']
```

## Supported formats

| Source | Target |
|---|---|
| HDF5 (`.h5`, `.hdf5`) | CBF (`.cbf`) |
| HDF5 (`.h5`, `.hdf5`) | TIF (`.tif`, `.tiff`) |
