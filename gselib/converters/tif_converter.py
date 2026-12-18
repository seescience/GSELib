# SPDX-License-Identifier: MIT

import logging
import math
from pathlib import Path

import numpy as np
from PIL import Image, TiffImagePlugin

from gselib.converters.base_converter import BaseConverter

__all__ = ["TIFConverter"]

_log = logging.getLogger(__name__)


def _to_pil_array(array: np.ndarray) -> np.ndarray:
    """Casts unsigned integer arrays to signed for PIL compatibility."""
    if array.dtype == np.uint16:
        return array.view(np.int16)
    if array.dtype in (np.uint32, np.uint64):
        return array.astype(np.int32)
    return array


def _build_header_text(metadata: dict) -> str:
    lines = []
    for key, value in metadata.items():
        if isinstance(value, float) and (math.isnan(value) or math.isinf(value)):
            continue
        lines.append(f"# {key} {value}\r\n")
    return "".join(lines)


class TIFConverter(BaseConverter):
    """Converts detector images to TIFF format."""

    @property
    def _extension(self) -> str:
        return "tif"

    def _write_one(self, filepath: Path, frame: np.ndarray, metadata: dict) -> None:
        arr = _to_pil_array(np.asarray(frame))
        image = Image.fromarray(arr)
        tiffinfo = TiffImagePlugin.ImageFileDirectory_v2()

        if metadata:
            header_text = _build_header_text(metadata)
            if header_text:
                tiffinfo[270] = header_text
            tag_id = 65010

            for key, value in metadata.items():
                if isinstance(value, float) and (math.isnan(value) or math.isinf(value)):
                    continue
                tiffinfo[tag_id] = f"{key}:{value}"
                tag_id += 1

        image.save(str(filepath), tiffinfo=tiffinfo)
