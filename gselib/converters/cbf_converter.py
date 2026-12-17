# SPDX-License-Identifier: MIT

import logging
import sys
from pathlib import Path

import fabio
import numpy as np

from gselib.converters.formats import FORMAT_EXT, FrameReaderProtocol
from gselib.converters.hdf5_reader import HDF5FrameReader

__all__ = ["CBFConverter"]

_log = logging.getLogger(__name__)


class CBFConverter:
    _READERS: dict[str, FrameReaderProtocol] = {
        "hdf5": HDF5FrameReader(),
    }

    def write_frames(self, frames: list[tuple[np.ndarray, dict]], basename: str, output_dir: Path, output_name: str | None, frame_number_width: int) -> None:
        single = len(frames) == 1
        naming_stem = Path(output_name).stem if (output_name and not single) else basename

        for i, (frame, metadata) in enumerate(frames):
            if single and output_name:
                name = output_name
            elif single:
                name = f"{basename}.cbf"
            else:
                name = f"{naming_stem}_{i:0{frame_number_width}d}.cbf"

            directory = output_dir / name
            if directory.exists():
                _log.warning(f"CBFConverter.write_frames: skipping existing file {directory}")
            else:
                image = fabio.cbfimage.CbfImage(data=np.asarray(frame))
                if metadata:
                    image.header.update({k: str(v) for k, v in metadata.items()})
                image.write(str(directory))

        _log.info(f"CBFConverter.write_frames: wrote {len(frames)} frame(s) to {output_dir}")

    def convert(
        self, directory: Path | str, basename: str, source_format: str, output_dir: Path | str, output_name: str | None = None, frame_number_width: int = 3
    ) -> None:
        """Converts files matching basename in directory to CBF. Pass * to convert all."""
        reader = self._READERS.get(source_format)

        if reader is None:
            supported = ", ".join(sorted(self._READERS))
            _log.error(f"CBFConverter.convert: unsupported source format {source_format} (supported: {supported})")
            return None

        directory = Path(directory)
        output_dir = Path(output_dir)

        pattern = "*" if basename == "*" else basename
        sources = sorted(f for ext in FORMAT_EXT[source_format] for f in directory.rglob(f"{pattern}.{ext}"))

        if not sources:
            _log.info(f"CBFConverter.convert: no {source_format} files found in {directory}")
            return

        output_dir.mkdir(parents=True, exist_ok=True)

        for src in sources:
            frames = reader(src)
            if frames:
                self.write_frames(frames, src.stem, output_dir, output_name, frame_number_width)

    def run(self, args: dict) -> None:
        """Converts to CBF from a dictionary."""
        log_file = args.get("log_file")
        if log_file:
            logging.basicConfig(filename=log_file, level=logging.INFO)
        else:
            logging.basicConfig(stream=sys.stderr, level=logging.INFO)

        self.convert(
            directory=args["directory"],
            basename=args["basename"],
            source_format=args["source_format"],
            output_dir=args["output_dir"],
            output_name=args.get("output_name"),
            frame_number_width=int(args.get("frame_number_width", 3)),
        )
