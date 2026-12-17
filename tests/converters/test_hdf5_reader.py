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


def _write_hdf5(path: Path, frames: int = 1, dataset_path: str = "entry/data/data") -> None:
    with h5py.File(str(path), "w") as fh:
        data = np.zeros((frames, 4, 4), dtype=np.uint32) if frames > 1 else np.zeros((4, 4), dtype=np.uint32)
        fh.create_dataset(dataset_path, data=data)


def _write_hdf5_with_attrs(path: Path, frames: int = 1, numeric: dict | None = None, strings: dict | None = None) -> None:
    with h5py.File(str(path), "w") as fh:
        data = np.zeros((frames, 4, 4), dtype=np.uint32) if frames > 1 else np.zeros((4, 4), dtype=np.uint32)
        fh.create_dataset("entry/data/data", data=data)
        grp = fh.require_group("entry/instrument/NDAttributes")
        for key, values in (numeric or {}).items():
            arr = np.asarray(values, dtype=np.float64)
            grp.create_dataset(key, data=arr)
        for key, value in (strings or {}).items():
            grp.create_dataset(key, data=np.bytes_(value))


@needs_deps
class TestHDF5FrameReader:
    def test_single_frame_returns_one_tuple(self, tmp_path):
        _write_hdf5(tmp_path / "f.h5", frames=1)
        frames = HDF5FrameReader()(tmp_path / "f.h5")
        assert len(frames) == 1
        frame, meta = frames[0]
        assert frame.shape == (4, 4)
        assert isinstance(meta, dict)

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

    def test_no_ndattributes_returns_empty_meta(self, tmp_path):
        _write_hdf5(tmp_path / "f.h5")
        _, meta = HDF5FrameReader()(tmp_path / "f.h5")[0]
        assert meta == {}

    def test_numeric_metadata_single_frame(self, tmp_path):
        _write_hdf5_with_attrs(tmp_path / "f.h5", numeric={"Omega": [45.0], "TwoTheta": [90.0]})
        _, meta = HDF5FrameReader()(tmp_path / "f.h5")[0]
        assert meta["Omega"] == pytest.approx(45.0)
        assert meta["TwoTheta"] == pytest.approx(90.0)

    def test_numeric_metadata_per_frame(self, tmp_path):
        _write_hdf5_with_attrs(tmp_path / "f.h5", frames=3, numeric={"Omega": [10.0, 20.0, 30.0]})
        frames = HDF5FrameReader()(tmp_path / "f.h5")
        assert frames[0][1]["Omega"] == pytest.approx(10.0)
        assert frames[1][1]["Omega"] == pytest.approx(20.0)
        assert frames[2][1]["Omega"] == pytest.approx(30.0)

    def test_scalar_metadata_repeats_for_all_frames(self, tmp_path):
        _write_hdf5_with_attrs(tmp_path / "f.h5", frames=3, numeric={"Omega": [45.0]})
        frames = HDF5FrameReader()(tmp_path / "f.h5")
        for _, meta in frames:
            assert meta["Omega"] == pytest.approx(45.0)

    def test_string_metadata(self, tmp_path):
        _write_hdf5_with_attrs(tmp_path / "f.h5", strings={"SampleName": "test_crystal"})
        _, meta = HDF5FrameReader()(tmp_path / "f.h5")[0]
        assert meta["SampleName"] == "test_crystal"

    def test_mixed_metadata(self, tmp_path):
        _write_hdf5_with_attrs(tmp_path / "f.h5", numeric={"Omega": [45.0]}, strings={"SampleName": "quartz"})
        _, meta = HDF5FrameReader()(tmp_path / "f.h5")[0]
        assert meta["Omega"] == pytest.approx(45.0)
        assert meta["SampleName"] == "quartz"
