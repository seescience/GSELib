# SPDX-License-Identifier: MIT

import logging
from pathlib import Path

import hdf5plugin
import h5py
import numpy as np

from gselib.converters.formats import find_hdf5_dataset
from gselib.utils.filelock import FileLock

__all__ = ["HDF5FrameReader"]

_log = logging.getLogger(__name__)

hdf5plugin.register()


class HDF5FrameReader:
    """Reads all frames and per-frame NDAttributes from a single HDF5 detector image file."""

    def __call__(self, source: Path) -> list[tuple[np.ndarray, dict]]:
        with FileLock(source):
            with h5py.File(str(source), "r") as fh:
                data = find_hdf5_dataset(fh)
                nd_arrays: dict[str, np.ndarray] = {}
                nd_strings: dict[str, str] = {}
                ndattr_grp = fh.get("entry/instrument/NDAttributes")
                if ndattr_grp is not None:
                    for key in ndattr_grp:
                        node = ndattr_grp[key]
                        if not isinstance(node, h5py.Dataset):
                            continue
                        try:
                            arr = np.atleast_1d(np.asarray(node[...], dtype=np.float64))
                            if len(arr) > 0:
                                nd_arrays[str(key)] = arr
                        except TypeError, ValueError:
                            try:
                                raw = node[...]
                                if isinstance(raw, bytes):
                                    nd_strings[str(key)] = raw.decode("utf-8", errors="replace").strip()
                                elif isinstance(raw, np.ndarray) and raw.dtype.kind in ("S", "U"):
                                    val = np.atleast_1d(raw)[0]
                                    if isinstance(val, bytes):
                                        val = val.decode("utf-8", errors="replace")
                                    nd_strings[str(key)] = str(val).strip()
                            except Exception:
                                pass

        if data is None:
            _log.warning(f"HDF5FrameReader: no image data found in {source}")
            return []

        if data.ndim == 2:
            meta: dict = {k: float(v[0]) for k, v in nd_arrays.items()}
            meta.update(nd_strings)
            return [(data, meta)]

        return [
            (
                np.asarray(data[i]),
                {k: float(v[i] if i < len(v) else v[-1]) for k, v in nd_arrays.items()} | nd_strings,
            )
            for i in range(data.shape[0])
        ]
