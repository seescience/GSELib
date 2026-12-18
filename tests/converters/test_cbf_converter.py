# SPDX-License-Identifier: MIT

from pathlib import Path

import pytest

try:
    import fabio
    import h5py
    import numpy as np

    _HAVE_DEPS = True
except ImportError:
    _HAVE_DEPS = False

from gselib.converters.cbf_converter import CBFConverter

needs_deps = pytest.mark.skipif(not _HAVE_DEPS, reason="h5py/fabio/numpy not installed")


def _write_hdf5(filepath: Path, frames: int = 1) -> None:
    with h5py.File(str(filepath), "w") as file:
        data = np.zeros((frames, 4, 4), dtype=np.uint32) if frames > 1 else np.zeros((4, 4), dtype=np.uint32)
        file.create_dataset("entry/data/data", data=data)


def _write_hdf5_with_attrs(path: Path, frames: int = 1, numeric: dict | None = None) -> None:
    with h5py.File(str(path), "w") as fh:
        data = np.zeros((frames, 4, 4), dtype=np.uint32) if frames > 1 else np.zeros((4, 4), dtype=np.uint32)
        fh.create_dataset("entry/data/data", data=data)
        grp = fh.require_group("entry/instrument/NDAttributes")
        for key, values in (numeric or {}).items():
            grp.create_dataset(key, data=np.asarray(values, dtype=np.float64))


def _convert(tmp_path, basename, **kwargs):
    out = tmp_path / "cbf"
    CBFConverter().convert(tmp_path, basename, "hdf5", out, **kwargs)
    return out


@needs_deps
class TestCBFConverter:
    def test_single_frame(self, tmp_path):
        _write_hdf5(tmp_path / "f.h5")
        assert (_convert(tmp_path, "f") / "f.cbf").exists()

    def test_single_frame_no_extra_files(self, tmp_path):
        _write_hdf5(tmp_path / "f.h5")
        out = _convert(tmp_path, "f")
        assert list(out.glob("*.cbf")) == [out / "f.cbf"]

    def test_multi_frame_numbered(self, tmp_path):
        _write_hdf5(tmp_path / "f.h5", frames=3)
        out = _convert(tmp_path, "f")
        assert (out / "f_001.cbf").exists()
        assert (out / "f_002.cbf").exists()
        assert (out / "f_003.cbf").exists()

    def test_multi_frame_custom_width(self, tmp_path):
        _write_hdf5(tmp_path / "f.h5", frames=2)
        out = _convert(tmp_path, "f", frame_number_width=5)
        assert (out / "f_00001.cbf").exists()
        assert (out / "f_00002.cbf").exists()

    def test_output_name_single_frame(self, tmp_path):
        _write_hdf5(tmp_path / "f.h5")
        out = tmp_path / "out"
        CBFConverter().convert(tmp_path, "f", "hdf5", out, output_name="result.cbf")
        assert (out / "result.cbf").exists()

    def test_output_name_multi_frame_uses_stem(self, tmp_path):
        _write_hdf5(tmp_path / "f.h5", frames=2)
        out = tmp_path / "out"
        CBFConverter().convert(tmp_path, "f", "hdf5", out, output_name="result.cbf")
        assert (out / "result_001.cbf").exists()
        assert (out / "result_002.cbf").exists()

    def test_file_in_subdirectory(self, tmp_path):
        (tmp_path / "sub").mkdir()
        _write_hdf5(tmp_path / "sub" / "f.h5")
        assert (_convert(tmp_path, "f") / "f.cbf").exists()

    def test_wildcard_converts_all(self, tmp_path):
        _write_hdf5(tmp_path / "a.h5")
        _write_hdf5(tmp_path / "b.h5")
        out = tmp_path / "cbf"
        CBFConverter().convert(tmp_path, "*", "hdf5", out)
        assert (out / "a.cbf").exists()
        assert (out / "b.cbf").exists()

    def test_missing_source_does_not_raise(self, tmp_path):
        CBFConverter().convert(tmp_path, "nonexistent", "hdf5", tmp_path / "cbf")

    def test_existing_file_not_overwritten(self, tmp_path):
        _write_hdf5(tmp_path / "f.h5")
        out = tmp_path / "cbf"
        out.mkdir()
        sentinel = out / "f.cbf"
        sentinel.write_bytes(b"original")
        CBFConverter().convert(tmp_path, "f", "hdf5", out)
        assert sentinel.read_bytes() == b"original"

    def test_unsupported_source_format_logs_error(self, tmp_path, caplog):
        import logging

        with caplog.at_level(logging.ERROR):
            CBFConverter().convert(tmp_path, "f", "tif", tmp_path / "cbf")
        assert "unsupported source format" in caplog.text
        assert "hdf5" in caplog.text

    def test_metadata_written_to_cbf_header(self, tmp_path):
        _write_hdf5_with_attrs(tmp_path / "f.h5", numeric={"Omega": [45.0], "TwoTheta": [90.0]})
        out = _convert(tmp_path, "f")
        img = fabio.open(str(out / "f.cbf"))
        header_contents = img.header.get("_array_data.header_contents", "")
        assert "Omega" in header_contents
        assert "TwoTheta" in header_contents

    def test_metadata_written_to_cbf_header_multi_frame(self, tmp_path):
        _write_hdf5_with_attrs(tmp_path / "f.h5", frames=2, numeric={"Omega": [10.0, 20.0]})
        out = _convert(tmp_path, "f")
        img0 = fabio.open(str(out / "f_001.cbf"))
        img1 = fabio.open(str(out / "f_002.cbf"))
        contents0 = img0.header.get("_array_data.header_contents", "")
        contents1 = img1.header.get("_array_data.header_contents", "")
        assert "Omega" in contents0
        assert "10.0" in contents0
        assert "20.0" in contents1

    def test_no_metadata_no_header_error(self, tmp_path):
        _write_hdf5(tmp_path / "f.h5")
        out = _convert(tmp_path, "f")
        img = fabio.open(str(out / "f.cbf"))
        assert isinstance(img.header, dict)

    def test_single_frame_auto_output(self, tmp_path):
        _write_hdf5(tmp_path / "f.h5")
        CBFConverter().convert(tmp_path, "f", "hdf5")
        assert (tmp_path / "f.cbf").exists()
        assert not (tmp_path / "cbf").exists()

    def test_multi_frame_auto_output(self, tmp_path):
        _write_hdf5(tmp_path / "f.h5", frames=3)
        CBFConverter().convert(tmp_path, "f", "hdf5")
        assert (tmp_path / "cbf" / "f_001.cbf").exists()


@needs_deps
class TestRunConversion:
    def _args(self, tmp_path, **kwargs):
        base = {
            "directory": str(tmp_path),
            "basename": "s",
            "source_format": "hdf5",
            "output_dir": str(tmp_path / "cbf"),
        }
        return {**base, **kwargs}

    def test_basic(self, tmp_path):
        _write_hdf5(tmp_path / "s.h5")
        CBFConverter().run(self._args(tmp_path))
        assert (tmp_path / "cbf" / "s.cbf").exists()

    def test_custom_width(self, tmp_path):
        _write_hdf5(tmp_path / "s.h5", frames=2)
        CBFConverter().run(self._args(tmp_path, frame_number_width=2))
        assert (tmp_path / "cbf" / "s_01.cbf").exists()
        assert (tmp_path / "cbf" / "s_02.cbf").exists()
