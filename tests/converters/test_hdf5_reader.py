# SPDX-License-Identifier: MIT

from pathlib import Path

import pytest

try:
    import h5py
    import numpy as np

    _HAVE_DEPS = True
except ImportError:
    _HAVE_DEPS = False

from gselib.converters.hdf5_reader import HDF5FrameReader

needs_deps = pytest.mark.skipif(not _HAVE_DEPS, reason="h5py/numpy not installed")


def _write_hdf5(dir: Path, frames: int = 1, dataset_path: str = "entry/data/data") -> None:
    with h5py.File(str(dir), "w") as file:
        data = np.zeros((frames, 4, 4), dtype=np.uint32) if frames > 1 else np.zeros((4, 4), dtype=np.uint32)
        file.create_dataset(dataset_path, data=data)


@needs_deps
class TestHDF5FrameReader:
    def test_single_frame_returns_one_array(self, tmp_path):
        _write_hdf5(tmp_path / "f.h5", frames=1)
        frames = HDF5FrameReader()(tmp_path / "f.h5")
        assert len(frames) == 1
        assert frames[0].shape == (4, 4)

    def test_multi_frame_returns_all(self, tmp_path):
        _write_hdf5(tmp_path / "f.h5", frames=3)
        frames = HDF5FrameReader()(tmp_path / "f.h5")
        assert len(frames) == 3

    def test_fallback_traversal(self, tmp_path):
        _write_hdf5(tmp_path / "f.h5", dataset_path="nonstandard/path/data")
        frames = HDF5FrameReader()(tmp_path / "f.h5")
        assert len(frames) == 1

    def test_empty_file_returns_empty_list(self, tmp_path):
        with h5py.File(str(tmp_path / "empty.h5"), "w"):
            pass
        frames = HDF5FrameReader()(tmp_path / "empty.h5")
        assert frames == []
