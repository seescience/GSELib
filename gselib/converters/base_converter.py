# SPDX-License-Identifier: MIT

import logging
import sys
from abc import ABC, abstractmethod
from pathlib import Path

import numpy as np

from gselib.converters.formats import FORMAT_EXT, FrameReaderProtocol
from gselib.converters.hdf5_reader import HDF5FrameReader

__all__ = ["BaseConverter"]

_log = logging.getLogger(__name__)


class BaseConverter(ABC):
    """Base class for frame-based detector image format converters."""

    _READERS: dict[str, FrameReaderProtocol] = {
        "hdf5": HDF5FrameReader(),
    }

    @property
    @abstractmethod
    def _extension(self) -> str: ...

    @abstractmethod
    def _write_one(self, filepath: Path, frame: np.ndarray, metadata: dict) -> None: ...

    def write_frames(self, frames: list[tuple[np.ndarray, dict]], basename: str, output_dir: Path, output_name: str | None, frame_number_width: int) -> None:
        """Names and writes each frame to output_dir, skipping files that already exist."""

        cls = self.__class__.__name__
        single = len(frames) == 1
        naming_stem = Path(output_name).stem if (output_name and not single) else basename

        for i, (frame, metadata) in enumerate(frames, start=1):
            if single and output_name:
                name = output_name
            elif single:
                name = f"{basename}.{self._extension}"
            else:
                name = f"{naming_stem}_{i:0{frame_number_width}d}.{self._extension}"

            filepath = output_dir / name
            if filepath.exists():
                _log.warning(f"{cls}.write_frames: skipping existing file {filepath}")
            else:
                self._write_one(filepath, frame, metadata)

        _log.info(f"{cls}.write_frames: wrote {len(frames)} frame(s) to {output_dir}")

    def convert(
        self,
        directory: Path | str,
        basename: str,
        source_format: str,
        output_dir: Path | str | None = None,
        output_name: str | None = None,
        frame_number_width: int = 3,
    ) -> None:
        """Converts files matching basename in directory to the target format. Pass * as basename to convert all files."""

        cls = self.__class__.__name__
        reader = self._READERS.get(source_format)

        if reader is None:
            supported = ", ".join(sorted(self._READERS))
            _log.error(f"{cls}.convert: unsupported source format {source_format} (supported: {supported})")
            return None

        directory = Path(directory)

        pattern = "*" if basename == "*" else basename
        sources = sorted(f for ext in FORMAT_EXT[source_format] for f in directory.rglob(f"{pattern}.{ext}"))

        if not sources:
            _log.info(f"{cls}.convert: no {source_format} files found in {directory}")
            return None

        for src in sources:
            frames = reader(src)
            if frames:
                if output_dir is None:
                    effective_dir = directory if len(frames) == 1 else directory / self._extension
                else:
                    effective_dir = Path(output_dir)

                effective_dir.mkdir(parents=True, exist_ok=True)
                self.write_frames(frames, src.stem, effective_dir, output_name, frame_number_width)

    def run(self, args: dict) -> None:
        """Converts from a dictionary of arguments, used for subprocess dispatch."""

        log_file = args.get("log_file")
        if log_file:
            logging.basicConfig(filename=log_file, level=logging.INFO)
        else:
            logging.basicConfig(stream=sys.stderr, level=logging.INFO)

        self.convert(
            directory=args["directory"],
            basename=args["basename"],
            source_format=args["source_format"],
            output_dir=args.get("output_dir"),
            output_name=args.get("output_name"),
            frame_number_width=int(args.get("frame_number_width", 3)),
        )
