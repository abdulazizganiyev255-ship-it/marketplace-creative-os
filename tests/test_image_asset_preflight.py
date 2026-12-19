import hashlib
import json
import sys
import tempfile
import unittest
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from preflight_image_asset import ImagePreflightError, inspect_image


class ImageAssetPreflightTests(unittest.TestCase):
    def make_image(self, path: Path, fmt="PNG", size=(512, 384), mode="RGB"):
        image = Image.new(mode, size, (20, 30, 40) if mode == "RGB" else (20, 30, 40, 128))
        image.save(path, format=fmt)
        return path

    def test_accepts_valid_png_and_returns_provenance_metadata(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = self.make_image(Path(tmp) / "packshot.png")
            digest = hashlib.sha256(path.read_bytes()).hexdigest()
            result = inspect_image(path)
            self.assertEqual(result["mime_type"], "image/png")
            self.assertEqual(result["width"], 512)
            self.assertEqual(result["height"], 384)
            self.assertEqual(result["sha256"], digest)
            self.assertEqual(result["byte_size"], path.stat().st_size)
            self.assertFalse(result["has_alpha"])

    def test_accepts_webp_and_detects_alpha(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = self.make_image(Path(tmp) / "transparent.webp", "WEBP", mode="RGBA")
            result = inspect_image(path)
            self.assertEqual(result["mime_type"], "image/webp")
            self.assertTrue(result["has_alpha"])

    def test_rejects_extension_that_disagrees_with_magic_bytes(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = self.make_image(Path(tmp) / "fake.jpg", "PNG")
            with self.assertRaises(ImagePreflightError):
                inspect_image(path)

    def test_rejects_non_image_bytes(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "fake.png"
            path.write_bytes(b"not an image at all")
            with self.assertRaises(ImagePreflightError):
                inspect_image(path)

    def test_rejects_corrupt_image_even_when_header_is_valid(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "corrupt.png"
            path.write_bytes(b"\x89PNG\r\n\x1a\n" + b"broken payload")
            with self.assertRaises(ImagePreflightError):
                inspect_image(path)

    def test_rejects_file_over_configured_byte_limit(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = self.make_image(Path(tmp) / "large.png")
            with self.assertRaises(ImagePreflightError):
                inspect_image(path, max_bytes=100)

    def test_rejects_too_small_source_dimensions(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = self.make_image(Path(tmp) / "tiny.png", size=(128, 128))
            with self.assertRaises(ImagePreflightError):
                inspect_image(path, min_dimension=256)

    def test_rejects_excessive_pixel_count_before_decode(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = self.make_image(Path(tmp) / "large-dim.png", size=(1200, 1200))
            with self.assertRaises(ImagePreflightError):
                inspect_image(path, max_pixels=1_000_000)

    def test_original_bytes_are_never_modified(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = self.make_image(Path(tmp) / "source.png")
            before = path.read_bytes()
            inspect_image(path)
            self.assertEqual(path.read_bytes(), before)

    def test_rejects_symbolic_link_input(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            original = self.make_image(root / "source.png")
            link = root / "linked.png"
            try:
                link.symlink_to(original)
            except (OSError, NotImplementedError):
                self.skipTest("symlinks unavailable on this runner")
            with self.assertRaises(ImagePreflightError):
                inspect_image(link)


    def test_accepts_jpeg(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = self.make_image(Path(tmp) / "packshot.jpg", "JPEG")
            result = inspect_image(path)
            self.assertEqual(result["mime_type"], "image/jpeg")
            self.assertEqual(result["format"], "JPEG")

    def test_reports_exif_oriented_dimensions_without_rewriting_source(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "rotated.jpg"
            image = Image.new("RGB", (512, 768), (30, 40, 50))
            exif = Image.Exif()
            exif[274] = 6
            image.save(path, format="JPEG", exif=exif)
            before = path.read_bytes()
            result = inspect_image(path)
            self.assertEqual((result["raw_width"], result["raw_height"]), (512, 768))
            self.assertEqual((result["width"], result["height"]), (768, 512))
            self.assertEqual(result["exif_orientation"], 6)
            self.assertEqual(path.read_bytes(), before)

    def test_rejects_non_positive_limits(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = self.make_image(Path(tmp) / "packshot.png")
            with self.assertRaises(ImagePreflightError):
                inspect_image(path, max_bytes=0)


if __name__ == "__main__":
    unittest.main()
