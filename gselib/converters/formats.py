# SPDX-License-Identifier: MIT

import importlib
from pathlib import Path
from typing import Protocol

import h5py
import numpy as np

__all__ = ["ConverterProtocol", "ConverterRegistry", "FORMAT_EXT", "FrameReaderProtocol", "find_hdf5_dataset", "normalise"]

# Extension mapping
FORMAT_EXT: dict[str, list[str]] = {
    "hdf5": ["h5", "hdf5"],
    "cbf": ["cbf"],
    "tif": ["tif", "tiff"],
}

# Reverse extension mapping
EXT_TO_FORMAT: dict[str, str] = {ext: format for format, extensions in FORMAT_EXT.items() for ext in extensions}

HDF5_DATA_PATHS: tuple[str, ...] = (
    "entry/data/data",
    "entry/instrument/detector/data",
)


def normalise(format: str) -> str:
    """Strip leading dot and lowercase."""
    key = format.lstrip(".").lower()
    return EXT_TO_FORMAT.get(key, key)


def find_hdf5_dataset(file: h5py.File) -> np.ndarray | None:
    """Looks for the dataset in a hdf5 file."""
    for entry in HDF5_DATA_PATHS:
        node = file.get(entry)
        if isinstance(node, h5py.Dataset) and node.ndim in (2, 3):
            return node[...]

    best = None

    def _visitor(_, obj):
        nonlocal best
        if isinstance(obj, h5py.Dataset) and obj.ndim in (2, 3):
            if best is None or obj.size > best.size:
                best = obj

    file.visititems(_visitor)
    return best[...] if best is not None else None


class ConverterProtocol(Protocol):
    def convert(
        self,
        directory: Path | str,
        basename: str,
        source_format: str,
        output_dir: Path | str | None = None,
        output_name: str | None = None,
        frame_number_width: int = 3,
    ) -> None: ...

    def run(self, args: dict) -> None: ...


class ConverterRegistry:
    _registry: dict[str, tuple[str, str]] = {
        "cbf": ("gselib.converters.cbf_converter", "CBFConverter"),
        "tif": ("gselib.converters.tif_converter", "TIFConverter"),
    }

    @classmethod
    def get(cls, target: str) -> ConverterProtocol:
        """Return the converter protocol for the target."""
        entry = cls._registry.get(target)
        if entry is None:
            supported = ", ".join(sorted(cls._registry))
            raise KeyError(f"no converter registered for {target!r} - supported: {supported}")
        module_path, class_name = entry
        return getattr(importlib.import_module(module_path), class_name)()

    @classmethod
    def supported_targets(cls) -> list[str]:
        return sorted(cls._registry)


class FrameReaderProtocol(Protocol):
    def __call__(self, source: Path) -> list[tuple[np.ndarray, dict]]: ...
