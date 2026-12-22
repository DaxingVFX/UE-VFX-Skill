"""Synthetic PNG regression tests. Standard library only."""
import contextlib
import io
from pathlib import Path
import runpy
import struct
import tempfile
import unittest
import zlib


ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "Unreal-VFX-skill" / "skills" / "unreal-vfx" / "scripts" / "vfx_tex.py"
TEX = runpy.run_path(str(SCRIPT))


def chunk(tag, payload):
    return (struct.pack(">I", len(payload)) + tag + payload
            + struct.pack(">I", zlib.crc32(tag + payload)))


def sample(path, width, mode, row, trns=None, palette=None):
    header = struct.pack(">IIBBBBB", width, 1, 8, mode, 0, 0, 0)
    data = b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", header)
    if palette is not None:
        data += chunk(b"PLTE", bytes(palette))
    if trns is not None:
        data += chunk(b"tRNS", bytes(trns))
    path.write_bytes(data + chunk(b"IDAT", zlib.compress(b"\0" + bytes(row))) + chunk(b"IEND", b""))


class TextureChannelTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.src = Path(tmp.name) / "src.png"
        self.out = Path(tmp.name) / "out.png"

    def pack(self, *options):
        with contextlib.redirect_stdout(io.StringIO()):
            TEX["cmd_pack"]([str(self.out), str(self.src), *options])
        return TEX["read_png"](self.out)[2]

    def test_rgb_matches_all_three_samples_and_keeps_hidden_color(self):
        row = [13, 7, 255, 13, 7, 254, 13, 8, 255, 12, 7, 255]
        sample(self.src, 4, 2, row, struct.pack(">HHH", 13, 7, 255))
        expected = bytes([13, 7, 255, 0, 13, 7, 254, 255, 13, 8, 255, 255, 12, 7, 255, 255])
        self.assertEqual(self.pack(), expected)

    def test_gray_key_zero_mid_and_max(self):
        for key in [0, 93, 255]:
            with self.subTest(key=key):
                sample(self.src, 3, 0, [0, 93, 255], struct.pack(">H", key))
                rgba = TEX["read_png"](self.src)[2]
                self.assertEqual(rgba[3::4], bytes(0 if v == key else 255 for v in [0, 93, 255]))
                self.assertEqual(rgba[0::4], bytes([0, 93, 255]))

    def test_no_key_stays_opaque(self):
        for ctype, row in [(0, [0, 255]), (2, [0, 0, 0, 255, 255, 255])]:
            with self.subTest(ctype=ctype):
                sample(self.src, 2, ctype, row)
                self.assertEqual(TEX["read_png"](self.src)[2][3::4], b"\xff\xff")

    def test_indexed_transparency_unchanged(self):
        sample(self.src, 2, 3, [0, 1], [40], [0, 0, 0, 255, 0, 0])
        self.assertEqual(TEX["read_png"](self.src)[2][3::4], bytes([40, 255]))

    def test_invalid_key(self):
        for ctype, row, trns in [(0, [0], [1, 0]), (2, [0, 0, 0], [0, 1])]:
            with self.subTest(ctype=ctype), self.assertRaisesRegex(ValueError, "tRNS"):
                sample(self.src, 1, ctype, row, trns)
                TEX["read_png"](self.src)

    def test_color_keeps_default_alpha_weighting(self):
        TEX["write_png"](self.src, 2, 2, bytes([255, 10, 0, 0, 0, 30, 64, 255] * 2))
        self.assertEqual(self.pack("--cell", "1"), bytes([0, 30, 64, 127]))

    def test_pack_independent_masks_rounds_each_channel(self):
        TEX["write_png"](self.src, 2, 2, bytes([255, 10, 0, 0, 0, 30, 64, 255] * 2))
        self.assertEqual(self.pack("--cell", "1", "--independent-channels"), bytes([128, 20, 32, 128]))

    def test_all_zero_alpha_does_not_erase_masks(self):
        data = bytes([21, 51, 81, 0] * 9)
        w, h, rgba = TEX["downscale"](3, 3, data, 3, independent_channels=True)
        self.assertEqual((w, h, rgba), (1, 1, bytes([21, 51, 81, 0])))

    def test_no_reduction_is_lossless(self):
        data = bytes([200, 7, 100, 0, 0, 10, 80, 254])
        TEX["write_png"](self.src, 2, 1, data)
        self.assertEqual(self.pack("--independent-channels"), data)

    def test_misspelled_option_cannot_silently_discard_mask_values(self):
        TEX["write_png"](self.src, 2, 2, bytes([42, 99, 1, 0] * 4))
        with self.assertRaisesRegex(SystemExit, "unknown option"):
            self.pack("--cell", "1", "--independent-channel")
        self.assertFalse(self.out.exists())

    def test_reject_conflicting_alpha_flags(self):
        TEX["write_png"](self.src, 1, 1, bytes([42, 99, 1, 0]))
        with self.assertRaisesRegex(SystemExit, "cannot be combined"):
            self.pack("--independent-channels", "--luma-alpha")
        self.assertFalse(self.out.exists())


if __name__ == "__main__":
    unittest.main()
