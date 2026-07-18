"""
icon_writer.py

PNG形式のICOファイルを書き出すクラス
Windows Vista以降対応

Author: Tekku Taro
"""

from __future__ import annotations

import io
import struct
from pathlib import Path

from PIL import Image


class IconWriter:
    """PNG形式のICOファイルを書き出す"""

    def save(
        self,
        images: dict[int, Image.Image],
        output_path: str | Path,
    ) -> None:
        """
        Parameters
        ----------
        images
            {16: Image, 32: Image, ...}
        output_path
            保存先 ico
        """

        if not images:
            raise ValueError("images が空です。")

        png_datas: list[tuple[int, bytes]] = []

        for size in sorted(images.keys()):

            img = images[size]

            if img.mode != "RGBA":
                img = img.convert("RGBA")

            if img.size != (size, size):
                raise ValueError(
                    f"{size}px画像のサイズが一致しません。"
                )

            buffer = io.BytesIO()

            img.save(
                buffer,
                format="PNG",
                optimize=True,
            )

            png_datas.append((size, buffer.getvalue()))

        output_path = Path(output_path)

        with output_path.open("wb") as fp:

            self._write_header(fp, len(png_datas))
            self._write_directory(fp, png_datas)

            for _, data in png_datas:
                fp.write(data)

    def _write_header(
        self,
        fp,
        image_count: int,
    ) -> None:
        """
        ICONDIR
        """

        fp.write(
            struct.pack(
                "<HHH",
                0,      # Reserved
                1,      # ICO
                image_count,
            )
        )

    def _write_directory(
        self,
        fp,
        png_datas: list[tuple[int, bytes]],
    ) -> None:
        """
        ICONDIRENTRY
        """

        offset = 6 + len(png_datas) * 16

        for size, data in png_datas:

            width = 0 if size == 256 else size
            height = 0 if size == 256 else size

            fp.write(
                struct.pack(
                    "<BBBBHHII",
                    width,
                    height,
                    0,          # color count
                    0,
                    1,          # planes
                    32,         # bit count
                    len(data),
                    offset,
                )
            )

            offset += len(data)