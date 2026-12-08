"""使用 lavfi 合成素材，验证 PR 对比视频和截图。"""

from contextlib import redirect_stderr
from io import StringIO
import json
from pathlib import Path
import re
import shutil
import struct
import subprocess
import sys
import tempfile
import unittest
from unittest import mock
import zlib

from scripts import compose_comparison


ROOT = Path(__file__).resolve().parents[2]
FFMPEG = shutil.which("ffmpeg")
FFPROBE = shutil.which("ffprobe")
MAX_BYTES = 10_000_000


def run_just(*args, timeout=10):
    return subprocess.run(["just", *args], cwd=ROOT, capture_output=True, text=True, timeout=timeout)


class CompareHelpTest(unittest.TestCase):
    def test_lab_lists_compare_and_retains_existing_commands(self):
        overview = run_just("lab")
        expected = run_just("help", "lab")
        self.assertEqual(overview.returncode, 0, overview.stderr)
        self.assertEqual(expected.returncode, 0, expected.stderr)
        self.assertEqual(overview.stdout, expected.stdout)
        for signature in ("compare [OPTIONS] <old> <new>", "playtest <scene> [ARGV]...", "window [SUITE [ARGV]...]"):
            self.assertIn(signature, overview.stdout)

    def test_help_flags_match_project_help(self):
        expected = run_just("help", "lab", "compare")
        self.assertEqual(expected.returncode, 0, expected.stderr)
        self.assertIn("Usage: just lab compare [OPTIONS] <old> <new>", expected.stdout)
        for flag in ("-h", "--help"):
            with self.subTest(flag=flag):
                actual = run_just("lab", "compare", flag)
                self.assertEqual(actual.returncode, 0, actual.stderr)
                self.assertEqual(actual.stdout, expected.stdout)

    def test_missing_inputs_point_to_compare_help(self):
        result = run_just("lab", "compare")
        self.assertEqual(result.returncode, 2, result.stderr)
        self.assertIn("the following arguments are required: old, new", result.stderr)
        self.assertIn("See `just help lab compare`.", result.stderr)


class ComparisonTestCase(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        filters = subprocess.check_output([FFMPEG, "-hide_banner", "-filters"], text=True)
        cls.has_drawtext = bool(re.search(r"(?m)^\s*\S+\s+drawtext\s", filters))

    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.work = Path(temporary.name)
        self.old = self.work / f"old input{self.suffix}"
        self.new = self.work / f"new input{self.suffix}"
        self.output = self.work / f"comparison{self.suffix}"

    def compare(self, *options):
        return run_just("lab", "compare", str(self.old), str(self.new), "-o", str(self.output), *options, timeout=90)

    def probe_output(self):
        return json.loads(subprocess.check_output(
            [
                FFPROBE, "-v", "error", "-show_entries",
                "stream=codec_name,pix_fmt,width,height,avg_frame_rate,nb_frames:format=duration,size",
                "-of", "json", str(self.output),
            ],
            text=True,
        ))

    def pixels(self, time, width, height, x, y):
        return subprocess.check_output([
            FFMPEG, "-nostdin", "-loglevel", "error", "-ss", str(time), "-i", str(self.output),
            "-frames:v", "1", "-vf", f"crop={width}:{height}:{x}:{y}", "-pix_fmt", "rgb24", "-threads", "1",
            "-f", "rawvideo", "-",
        ])

@unittest.skipUnless(FFMPEG and FFPROBE, "FFmpeg and ffprobe are required for comparison video tests")
class ComposeComparisonTest(ComparisonTestCase):
    suffix = ".mp4"

    @classmethod
    def setUpClass(cls):
        encoders = subprocess.check_output([FFMPEG, "-hide_banner", "-encoders"], text=True)
        if not re.search(r"(?m)^\s*\S+\s+libx264\s", encoders):
            raise unittest.SkipTest("FFmpeg with libx264 is required for comparison video tests")
        super().setUpClass()

    def generate(self, path, video_filter, *inputs):
        subprocess.run(
            [
                FFMPEG, "-nostdin", "-hide_banner", "-loglevel", "error", "-f", "lavfi", "-i", video_filter,
                *inputs, "-c:v", "libx264", "-preset", "ultrafast", "-crf", "10", "-pix_fmt", "yuv420p",
                str(path),
            ],
            check=True,
        )

    def test_stacks_and_labels_unequal_clips_and_freezes_shorter_at_its_last_frame(self):
        self.generate(self.old, "color=red:s=320x240:r=24:d=0.5,drawbox=color=lime:t=fill:enable='gte(t,0.25)'")
        self.generate(self.new, "color=blue:s=320x180:r=60:d=1", "-f", "lavfi", "-i", "sine=duration=1")

        result = self.compare()
        self.assertEqual(result.returncode, 0, result.stderr)
        info = self.probe_output()
        self.assertEqual(info["streams"], [{
            "codec_name": "h264", "width": 2560, "height": 720,
            "pix_fmt": "yuv420p", "avg_frame_rate": "60/1", "nb_frames": "60",
        }])
        self.assertAlmostEqual(float(info["format"]["duration"]), 1.0)
        self.assertLessEqual(self.output.stat().st_size, MAX_BYTES)
        data = self.output.read_bytes()
        self.assertLess(data.index(b"moov"), data.index(b"mdat"))

        self.assertGreater(self.pixels(0.1, 2, 2, 640, 300)[0], 200)
        self.assertGreater(self.pixels(0.8, 2, 2, 640, 300)[1], 200)
        self.assertGreater(self.pixels(0.8, 2, 2, 1920, 300)[2], 200)
        self.assertLess(max(self.pixels(0.8, 2, 2, 80, 300)), 20)
        for x in (16, 1296):
            badge = self.pixels(0.8, 52, 44, x, 16)
            self.assertTrue(any(min(badge[i:i + 3]) > 200 for i in range(0, len(badge), 3)))

    def test_preserves_the_shorter_clips_last_source_frame_after_downsampling(self):
        self.generate(self.new, "color=blue:s=320x180:r=60:d=1")
        for frames in (60, 59):
            with self.subTest(source_frames=frames):
                self.old = self.work / f"old-{frames}.mp4"
                self.output = self.work / f"comparison-{frames}.mp4"
                self.generate(
                    self.old,
                    f"color=red:s=320x180:r=120:d=0.5,trim=end_frame={frames},"
                    f"drawbox=color=lime:t=fill:enable='gte(n,{frames - 1})'",
                )

                result = self.compare()
                self.assertEqual(result.returncode, 0, result.stderr)
                self.assertEqual(self.probe_output()["streams"][0]["nb_frames"], "60")
                self.assertGreater(self.pixels(0.4, 2, 2, 640, 300)[0], 200)
                self.assertGreater(self.pixels(0.75, 2, 2, 640, 300)[1], 200)

    def test_reencodes_oversize_comparison_without_cutting_the_clip(self):
        self.generate(self.old, "nullsrc=s=1280x720:r=30:d=1.5,noise=alls=100:allf=t+u:all_seed=1987")
        shutil.copyfile(self.old, self.new)

        result = self.compare()
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("above the 10,000,000-byte limit", result.stderr)
        self.assertLessEqual(self.output.stat().st_size, MAX_BYTES)
        output = self.probe_output()
        self.assertAlmostEqual(float(output["format"]["duration"]), 1.5)
        self.assertEqual(output["streams"][0]["nb_frames"], "45")

    def test_custom_label_arguments_or_drawtext_diagnostic(self):
        self.generate(self.old, "color=red:s=320x180:r=60:d=0.2")
        self.generate(self.new, "color=blue:s=320x180:r=30:d=0.2")

        result = self.compare("--old-label", "old: 'abc123' 100%", "--new-label", "new [def456]")
        if self.has_drawtext:
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertEqual(self.probe_output()["streams"][0]["avg_frame_rate"], "60/1")
            for x in (80, 1360):
                extra_text = self.pixels(0.1, 192, 52, x, 12)
                self.assertTrue(any(min(extra_text[i:i + 3]) > 200 for i in range(0, len(extra_text), 3)))
        else:
            self.assertNotEqual(result.returncode, 0)
            self.assertIn("Custom labels require FFmpeg with drawtext", result.stderr)
            self.assertIn("Use the default labels and put the SHAs in the PR observation text", result.stderr)
            self.assertFalse(self.output.exists())


class ImageConversionSupportTest(unittest.TestCase):
    def test_rejects_screenshot_composition_without_color_and_alpha_conversion(self):
        with mock.patch.object(compose_comparison.shutil, "which", side_effect=lambda name: name), mock.patch.object(
            compose_comparison.subprocess, "check_output", return_value="Filter scale\n",
        ):
            with self.assertRaisesRegex(ValueError, "requires FFmpeg scale with color conversion and alphablend"):
                compose_comparison.compose((Path("old.png"), Path("new.png")), Path("comparison.png"), (None, None))


@unittest.skipUnless(FFMPEG and FFPROBE, "FFmpeg and ffprobe are required for comparison image tests")
class ComposeComparisonImageTest(ComparisonTestCase):
    suffix = ".png"

    @classmethod
    def setUpClass(cls):
        if not compose_comparison.supports_image_conversion(FFMPEG):
            raise unittest.SkipTest("FFmpeg scale with color conversion and alphablend is required for comparison image tests")
        super().setUpClass()

    def generate(self, path, color, size, *options, frames=1, pixel_format="rgb24"):
        subprocess.run(
            [
                FFMPEG, "-nostdin", "-hide_banner", "-loglevel", "error", "-f", "lavfi",
                "-i", f"color={color}:s={size},format={pixel_format}", "-frames:v", str(frames), *options, str(path),
            ],
            check=True,
        )

    def test_stacks_and_labels_unequal_images(self):
        self.generate(self.old, "red", "1280x720")
        self.generate(self.new, "blue", "800x600")

        result = self.compare()
        self.assertEqual(result.returncode, 0, result.stderr)
        stream, = self.probe_output()["streams"]
        self.assertEqual((stream["codec_name"], stream["width"], stream["height"]), ("png", 2560, 720))
        self.assertEqual(self.pixels(0, 2, 2, 640, 300), bytes((255, 0, 0)) * 4)
        self.assertEqual(self.pixels(0, 2, 2, 1920, 300), bytes((0, 0, 255)) * 4)
        self.assertEqual(self.pixels(0, 2, 2, 1360, 300), bytes(12))
        for x in (16, 1296):
            badge = self.pixels(0, 52, 44, x, 16)
            self.assertTrue(any(min(badge[i:i + 3]) > 200 for i in range(0, len(badge), 3)))

    def test_accepts_jpeg_with_png(self):
        self.generate(self.old, "red", "1280x720")
        self.new = self.new.with_suffix(".JPG")
        self.generate(self.new, "blue", "800x600")

        result = self.compare()
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertGreater(self.pixels(0, 2, 2, 1920, 300)[2], 240)

    def add_png_chunk(self, path, kind, data):
        # 将色彩标记插在 PNG 签名和 IHDR 后，保留 lavfi 生成的像素。
        image = path.read_bytes()
        chunk = struct.pack("!I", len(data)) + kind + data + struct.pack("!I", zlib.crc32(kind + data))
        path.write_bytes(image[:33] + chunk + image[33:])

    def test_flattens_transparent_pixels_onto_black(self):
        self.generate(self.old, "red@0.0", "1280x720", pixel_format="rgba")
        self.generate(self.new, "lime@0.5", "800x600", pixel_format="rgba")

        result = self.compare()
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(self.pixels(0, 1, 1, 640, 300), bytes(3))
        red, green, blue = self.pixels(0, 1, 1, 1920, 300)
        self.assertEqual((red, blue), (0, 0))
        self.assertIn(green, (127, 128))

    def test_converts_display_p3_and_preserves_srgb_pixels(self):
        for image in (self.old, self.new):
            self.generate(image, "0xC36423", "1280x720")
        self.add_png_chunk(self.old, b"cICP", bytes((12, 13, 0, 1)))
        self.add_png_chunk(self.new, b"sRGB", bytes((1,)))

        result = self.compare()
        self.assertEqual(result.returncode, 0, result.stderr)
        for actual, expected in zip(self.pixels(0, 1, 1, 640, 300), (209, 93, 0)):
            self.assertAlmostEqual(actual, expected, delta=3)
        self.assertEqual(self.pixels(0, 1, 1, 1920, 300), bytes((195, 100, 35)))
        color_info = subprocess.check_output([
            FFPROBE, "-v", "error", "-show_entries", "stream=color_primaries,color_transfer,color_space,color_range",
            "-of", "json", str(self.output),
        ], text=True)
        stream, = json.loads(color_info)["streams"]
        self.assertEqual(stream, {
            "color_range": "pc", "color_space": "gbr", "color_transfer": "iec61966-2-1", "color_primaries": "bt709",
        })

    def test_reports_unknown_color_markers(self):
        for image in (self.old, self.new):
            self.generate(image, "0xC36423", "1280x720")
        self.add_png_chunk(self.old, b"cICP", bytes((255, 255, 0, 1)))
        result = self.compare()
        self.assertIn("unrecognized cICP", result.stderr)

    @unittest.skipUnless(sys.platform == "darwin" and shutil.which("/usr/bin/sips"), "macOS ColorSync is required")
    def test_converts_icc_only_display_p3_with_colorsync_and_cleans_up(self):
        self.generate(self.old, "0xC36423", "1280x720")
        self.generate(self.new, "0xC36423", "1280x720")
        profile = compose_comparison.MACOS_SRGB_PROFILE.with_name("Display P3.icc").read_bytes()
        self.add_png_chunk(self.old, b"iCCP", b"Display P3\0\0" + zlib.compress(profile))
        original = {path: (path.read_bytes(), path.stat().st_mtime_ns) for path in (self.old, self.new)}
        scratch = self.work / "scratch"
        scratch.mkdir()

        # 即使测试机器的 FFmpeg 能直接识别 ICC，也执行真正的 ColorSync 转换。
        with (
            mock.patch.object(compose_comparison, "probe_image", side_effect=(None, compose_comparison.SRGB)),
            mock.patch.object(tempfile, "tempdir", str(scratch)),
        ):
            compose_comparison.compose((self.old, self.new), self.output, (None, None))

        for actual, expected in zip(self.pixels(0, 1, 1, 640, 300), (209, 93, 0)):
            self.assertAlmostEqual(actual, expected, delta=1)
        self.assertEqual(self.pixels(0, 1, 1, 1920, 300), bytes((195, 100, 35)))
        for path, (contents, mtime_ns) in original.items():
            self.assertEqual(path.read_bytes(), contents)
            self.assertEqual(path.stat().st_mtime_ns, mtime_ns)
        self.assertEqual(list(scratch.iterdir()), [])

    def test_rejects_unreadable_icc_when_colorsync_is_unavailable(self):
        self.old.touch()
        probe_result = subprocess.CompletedProcess([], 0, stdout=json.dumps({
            "format": {"format_name": "png_pipe"},
            "streams": [{"codec_name": "png"}],
            "frames": [{"side_data_list": [{"side_data_type": "ICC profile"}]}],
        }), stderr="")
        scratch = self.work / "scratch"
        scratch.mkdir()
        tools = {"ffmpeg": FFMPEG, "ffprobe": FFPROBE}
        with (
            mock.patch.object(shutil, "which", side_effect=tools.get),
            mock.patch.object(compose_comparison, "supports_image_conversion", return_value=True),
            mock.patch.object(compose_comparison.subprocess, "run", return_value=probe_result),
            mock.patch.object(tempfile, "tempdir", str(scratch)),
        ):
            for platform in ("darwin", "linux"):
                with self.subTest(platform=platform), mock.patch.object(sys, "platform", platform):
                    with self.assertRaisesRegex(ValueError, "embedded ICC profile.*liblcms2 or convert the image to sRGB"):
                        compose_comparison.compose((self.old, self.new), self.output, (None, None))
                    self.assertFalse(self.output.exists())
                    self.assertEqual(list(scratch.iterdir()), [])

    def test_rejects_disguised_video_and_animated_png(self):
        self.generate(self.new, "blue", "800x600")
        video = self.work / "video.mp4"
        self.generate(video, "red", "320x180", "-c:v", "mpeg4", frames=2)
        disguised = video.with_suffix(".png")
        video.rename(disguised)
        animated = self.work / "animated.png"
        self.generate(animated, "red", "320x180", "-f", "apng", frames=2)

        for self.old, diagnostic in (
            (disguised, "Expected a single-frame PNG or JPEG matching its extension"),
            (animated, "Animated PNG is not supported"),
        ):
            with self.subTest(path=self.old):
                result = self.compare()
                self.assertEqual(result.returncode, 1, result.stderr)
                self.assertIn(diagnostic, result.stderr)
                self.assertFalse(self.output.exists())

    def test_rejects_mixed_inputs_and_mismatched_output_extensions(self):
        self.generate(self.old, "red", "1280x720")
        self.generate(self.new, "blue", "800x600")
        video = self.work / "video.mp4"
        self.generate(video, "blue", "320x180", "-c:v", "mpeg4")
        cases = (
            (self.old, video, self.output, "cannot mix image and video inputs"),
            (video, self.new, self.output, "cannot mix image and video inputs"),
            (self.old, self.new, self.output.with_suffix(".mp4"), "expected a new .png path"),
            (video, video, self.output, "expected a new .mp4 path"),
        )
        for old, new, output, diagnostic in cases:
            with self.subTest(old=old, new=new, output=output):
                self.old, self.new, self.output = old, new, output
                result = self.compare()
                self.assertEqual(result.returncode, 2, result.stderr)
                self.assertIn(diagnostic, result.stderr)
                self.assertFalse(output.exists())

    def test_reduces_oversize_png_dimensions_and_reports_failure_if_limit_is_unreachable(self):
        self.generate(self.old, "red", "1280x720")
        self.generate(self.new, "blue", "800x600")
        result = self.compare()
        self.assertEqual(result.returncode, 0, result.stderr)
        limit = self.output.stat().st_size - 1

        self.output = self.work / "smaller.png"
        with mock.patch.object(compose_comparison, "MAX_BYTES", limit), redirect_stderr(StringIO()) as error:
            compose_comparison.compose((self.old, self.new), self.output, (None, None))
        self.assertIn(f"above the {limit:,}-byte limit", error.getvalue())
        self.assertLessEqual(self.output.stat().st_size, limit)
        stream, = self.probe_output()["streams"]
        self.assertEqual((stream["width"], stream["height"]), (1920, 540))

        self.output = self.work / "too-large.png"
        with mock.patch.object(compose_comparison, "MAX_BYTES", 1), redirect_stderr(StringIO()):
            with self.assertRaisesRegex(ValueError, "still too large after reducing its dimensions"):
                compose_comparison.compose((self.old, self.new), self.output, (None, None))
        self.assertFalse(self.output.exists())

    def test_custom_image_label_or_drawtext_diagnostic(self):
        self.generate(self.old, "red", "1280x720")
        self.generate(self.new, "blue", "800x600")

        result = self.compare("--old-label", "old: 'abc123' 100%")
        if self.has_drawtext:
            self.assertEqual(result.returncode, 0, result.stderr)
            for x, width in ((80, 192), (1296, 52)):
                text = self.pixels(0, width, 44, x, 16)
                self.assertTrue(any(min(text[i:i + 3]) > 200 for i in range(0, len(text), 3)))
        else:
            self.assertNotEqual(result.returncode, 0)
            self.assertIn("Custom labels require FFmpeg with drawtext", result.stderr)
            self.assertFalse(self.output.exists())
