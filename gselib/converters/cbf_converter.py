# SPDX-License-Identifier: MIT

import logging
from pathlib import Path

import fabio
import numpy as np

from gselib.converters.base_converter import BaseConverter

__all__ = ["CBFConverter"]

_log = logging.getLogger(__name__)


class CBFConverter(BaseConverter):
    """Converts detector images to CBF format."""

    @property
    def _extension(self) -> str:
        return "cbf"

    def _write_one(self, filepath: Path, frame: np.ndarray, metadata: dict) -> None:
        image = fabio.cbfimage.CbfImage(data=np.asarray(frame))
        if metadata:
            image.header.update({key: str(value) for key, value in metadata.items()})
        image.write(str(filepath))
