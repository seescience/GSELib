# SPDX-License-Identifier: MIT

import logging
from pathlib import Path

import h5py

from gselib.converters.formats import find_hdf5_dataset
from gselib.utils.filelock import FileLock

__all__ = ["HDF5FrameReader"]

_log = logging.getLogger(__name__)


class HDF5FrameReader:
    """Reads all frames from a single HDF5 detector image file, returning a list of 2-D arrays."""

    def __call__(self, source: Path) -> list:
        with FileLock(source):
            with h5py.File(str(source), "r") as file:
                dataset = find_hdf5_dataset(file)

        if dataset is None:
            _log.warning(f"HDF5FrameReader: no image data found in {source}")
            return []

        if dataset.ndim == 2:
            return [dataset]

        return [dataset[i] for i in range(dataset.shape[0])]
