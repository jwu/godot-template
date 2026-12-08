#!/usr/bin/env python3
"""Compose old and new Playtest clips or screenshots into one side-by-side comparison."""

from __future__ import annotations

import argparse
from collections.abc import Sequence
from fractions import Fraction
import json
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile


MAX_BYTES = 10_000_000
IMAGE_FORMATS = {
    ".png": ("png", "png_pipe"),
    ".jpg": ("mjpeg", "jpeg_pipe"),
    ".jpeg": ("mjpeg", "jpeg_pipe"),
}
SRGB = ("bt709", "iec61966-2-1")
MACOS_SRGB_PROFILE = Path("/System/Library/ColorSync/Profiles/sRGB Profile.icc")
# 「旧」「新」用 macOS AppKit 生成 52×44 RGBA PNG，30 pt 黑体白字、78% 不透明黑底。
LABELS = Path(__file__).resolve().with_name("comparison_labels")


def probe(ffprobe: str, path: Path, fields: str, *options: str) -> str:
    return subprocess.check_output(
        [ffprobe, "-v", "error", *options, "-show_entries", fields, "-of", "csv=p=0", str(path)],
        text=True,
    ).strip()


def supports_image_conversion(ffmpeg: str) -> bool:
    help_text = subprocess.check_output([ffmpeg, "-hide_banner", "-h", "filter=scale"], text=True)
    return all(re.search(rf"(?m)^\s*-?{option}\s", help_text) for option in (
        "in_primaries", "in_transfer", "out_primaries", "out_transfer", "alphablend", "uniform_color",
    ))


def probe_image(ffprobe: str, path: Path) -> tuple[str, str] | None:
    codec, demuxer = IMAGE_FORMATS[path.suffix.lower()]
    # 从单个文件读取，避免 image2 将路径中的 % 解释成序列模式。
    with path.open("rb") as image:
        result = subprocess.run(
            [
                ffprobe, "-v", "warning", "-flags2", "+icc_profiles", "-read_intervals", "%+#2",
                "-show_frames", "-show_entries",
                "format=format_name:stream=codec_name:frame=color_primaries,color_transfer:frame_tags=gamma:"
                "frame_side_data=side_data_type",
                "-of", "json", "pipe:0",
            ],
            stdin=image,
            capture_output=True,
            text=True,
        )
    info = json.loads(result.stdout) if result.returncode == 0 else {}
    actual_format = info.get("format", {}).get("format_name")
    codecs = [stream.get("codec_name") for stream in info.get("streams", [])]
    frames = info.get("frames", [])
    if actual_format == "apng":
        raise ValueError(f"Animated PNG is not supported. Use a single-frame PNG: {path}")
    if actual_format != demuxer or codecs != [codec] or len(frames) != 1:
        raise ValueError(f"Expected a single-frame PNG or JPEG matching its extension: {path}")

    frame = frames[0]
    primaries = frame.get("color_primaries")
    transfer = frame.get("color_transfer")
    has_icc = any(side.get("side_data_type") == "ICC profile" for side in frame.get("side_data_list", []))
    if result.stderr:
        print(f"ffprobe warnings for {path}:\n{result.stderr}", file=sys.stderr, end="")
    if has_icc and not (primaries and transfer):
        return None
    gamma = frame.get("tags", {}).get("gamma")
    if not transfer and gamma and abs(Fraction(gamma) - Fraction("0.45455")) > Fraction("0.0001"):
        raise ValueError(f"FFmpeg could not map PNG gamma {gamma} in {path}. Convert it to sRGB first.")
    return primaries or SRGB[0], transfer or SRGB[1]


def convert_image_to_srgb(source: Path, destination: Path) -> None:
    sips = shutil.which("/usr/bin/sips") if sys.platform == "darwin" else None
    remedy = "Use FFmpeg built with liblcms2 or convert the image to sRGB first."
    if not sips or not MACOS_SRGB_PROFILE.is_file():
        raise ValueError(f"FFmpeg could not interpret the embedded ICC profile in {source}. {remedy}")
    # 临时文件统一用 PNG，避免对 JPEG 重新做有损编码。
    result = subprocess.run(
        [sips, "-m", str(MACOS_SRGB_PROFILE), "-s", "format", "png", str(source), "--out", str(destination)],
        stdout=subprocess.DEVNULL,
    )
    if result.returncode or not destination.is_file():
        raise ValueError(f"ColorSync could not convert the embedded ICC profile in {source}. {remedy}")


def comparison_filters(
    width: int, height: int, fps: int, labels: tuple[str | None, str | None],
    image_colors: Sequence[tuple[str, str]] | None = None,
) -> str:
    # dar 包含像素宽高比。先等比缩放，再补到左右等宽的画布。
    fit_width = f"'max(2,2*trunc(min({width},{height}*dar)/2))'"
    fit_height = f"'max(2,2*trunc(min({height},{width}/dar)/2))'"
    filters = []
    image_index = 2
    for index, label in enumerate(labels):
        panel = f"[{index}:v:0]setpts=PTS-STARTPTS,"
        scale = f"scale={fit_width}:{fit_height}"
        if image_colors is None:
            # 帧向下取整，结束点向上取整，让源末帧始终有一个可用的输出帧位。
            panel += f"fps={fps}:start_time=0:round=down:eof_action=pass,"
            pixel_format = "yuv420p"
        else:
            primaries, transfer = image_colors[index]
            scale += (
                f":in_primaries={primaries}:in_transfer={transfer}"
                f":out_primaries={SRGB[0]}:out_transfer={SRGB[1]}:out_range=pc:alphablend=uniform_color"
            )
            pixel_format = "rgb24"
        panel += f"{scale},setsar=1,pad={width}:{height}:(ow-iw)/2:(oh-ih)/2,format={pixel_format}"
        offset = height // 45
        if label is None:
            panel += f"[panel{index}];[panel{index}][{image_index}:v:0]overlay={offset}:{offset}"
            if image_colors is not None:
                panel += ":format=rgb"
            image_index += 1
        else:
            panel += (
                f",drawtext=textfile=label{index}.txt:expansion=none:x={offset}:y={offset}:"
                f"fontsize={height // 24}:fontcolor=white:box=1:boxcolor=black@0.78:boxborderw=6"
            )
        filters.append(f"{panel}[side{index}]")
    # hstack 延续已结束一侧的末帧，直到另一侧播完。
    stack = "[side0][side1]hstack=shortest=0"
    if image_colors is not None:
        # 拼图有自己的颜色标记，清除源图附带的 ICC 和 EXIF 等数据。
        stack += f",sidedata=mode=delete,setparams=range=full:color_primaries={SRGB[0]}:color_trc={SRGB[1]}:colorspace=gbr"
    return ";".join([*filters, f"{stack}[out]"])


def compose(inputs: tuple[Path, Path], output: Path, labels: tuple[str | None, str | None]) -> None:
    is_image = inputs[0].suffix.lower() in IMAGE_FORMATS
    ffmpeg = shutil.which("ffmpeg")
    ffprobe = shutil.which("ffprobe")
    if not ffmpeg or not ffprobe:
        if is_image:
            raise ValueError("FFmpeg and ffprobe are required on PATH for screenshot comparison")
        raise ValueError("FFmpeg and ffprobe are required on PATH (install FFmpeg with libx264)")
    if any(label is not None for label in labels):
        available = subprocess.check_output([ffmpeg, "-hide_banner", "-filters"], text=True)
        if not re.search(r"(?m)^\s*\S+\s+drawtext\s", available):
            raise ValueError("Custom labels require FFmpeg with drawtext. Use the default labels and put the SHAs in the PR observation text.")

    fps = 30
    if is_image:
        if not supports_image_conversion(ffmpeg):
            raise ValueError("Screenshot comparison requires FFmpeg scale with color conversion and alphablend support (FFmpeg 9 works).")
    else:
        for path in inputs:
            rate = probe(ffprobe, path, "stream=avg_frame_rate", "-select_streams", "v:0")
            if not rate:
                raise ValueError(f"No video stream in {path}")
            if rate not in ("N/A", "0/0") and Fraction(rate) > 30:
                fps = 60

    with tempfile.TemporaryDirectory(prefix="compose-comparison-") as directory:
        work = Path(directory)
        candidate = work / f"comparison{output.suffix.lower()}"
        sources = []
        image_colors = None
        if is_image:
            image_colors = []
            for index, path in enumerate(inputs):
                colors = probe_image(ffprobe, path)
                if colors is None:
                    converted = work / f"srgb-{index}.png"
                    convert_image_to_srgb(path, converted)
                    path, colors = converted, SRGB
                sources.extend(["-f", IMAGE_FORMATS[path.suffix.lower()][1], "-i", str(path)])
                image_colors.append(colors)
        else:
            sources = ["-i", str(inputs[0]), "-i", str(inputs[1])]
        for index, (side, label) in enumerate(zip(("old", "new"), labels)):
            if label is None:
                sources.extend(["-i", str(LABELS / f"{side}.png")])
            else:
                (work / f"label{index}.txt").write_text(label, encoding="utf-8")

        duration = 0.0
        attempts = ((720, None), (540, None), (360, None)) if is_image else (
            (720, None), (720, 0.9), (540, 0.8), (360, 0.7),
        )
        for height, budget in attempts:
            width = (height * 16 // 9) // 2 * 2
            if is_image:
                encoding = ["-frames:v", "1", "-c:v", "png", "-pix_fmt", "rgb24", "-update", "1"]
            else:
                if budget is None:
                    quality = ["-crf", "23"]
                else:
                    bitrate = str(max(1000, int(budget * MAX_BYTES * 8 / duration)))
                    quality = ["-b:v", bitrate, "-maxrate", bitrate, "-bufsize", bitrate]
                encoding = [
                    "-an", "-c:v", "libx264", "-preset", "veryfast", *quality,
                    "-pix_fmt", "yuv420p", "-movflags", "+faststart",
                ]
            subprocess.run(
                [
                    ffmpeg, "-nostdin", "-hide_banner", "-loglevel", "error", "-xerror",
                    "-abort_on", "empty_output", "-y", *sources,
                    "-filter_complex", comparison_filters(width, height, fps, labels, image_colors), "-map", "[out]",
                    *encoding, str(candidate),
                ],
                cwd=work,
                check=True,
            )
            size = candidate.stat().st_size
            if size <= MAX_BYTES:
                break
            if not is_image and budget is None:
                duration = float(probe(ffprobe, candidate, "format=duration"))
            print(f"Encoded {size:,} bytes, above the {MAX_BYTES:,}-byte limit.", file=sys.stderr)
        else:
            if is_image:
                raise ValueError("PNG comparison is still too large after reducing its dimensions.")
            raise ValueError("Comparison is still too large after re-encoding. Trim both clips and try again.")

        destination = output.open("xb")
        try:
            with destination, candidate.open("rb") as source:
                shutil.copyfileobj(source, destination)
        except (OSError, KeyboardInterrupt):
            output.unlink(missing_ok=True)
            raise


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("old", type=Path, help="old version MP4, PNG or JPEG, placed on the left")
    parser.add_argument("new", type=Path, help="new version MP4, PNG or JPEG, placed on the right")
    parser.add_argument("-o", "--output", type=Path, help="new output path (default: comparison.mp4 or comparison.png)")
    parser.add_argument("--old-label", help="left label (default: 旧)")
    parser.add_argument("--new-label", help="right label (default: 新)")
    args = parser.parse_args()

    inputs = tuple(path.expanduser().absolute() for path in (args.old, args.new))
    supported_suffixes = IMAGE_FORMATS.keys() | {".mp4"}
    for path in inputs:
        if path.suffix.lower() not in supported_suffixes or not path.is_file():
            parser.error(f"expected an existing MP4, PNG or JPEG: {path}")
    images = [path.suffix.lower() in IMAGE_FORMATS for path in inputs]
    if images[0] != images[1]:
        parser.error("cannot mix image and video inputs; supply two images or two MP4 videos")
    suffix = ".png" if images[0] else ".mp4"
    output = (args.output or Path(f"comparison{suffix}")).expanduser().absolute()
    if output.suffix.lower() != suffix or not output.parent.is_dir():
        parser.error(f"expected a new {suffix} path in an existing directory: {output}")
    if output.exists() or output.is_symlink():
        parser.error(f"output already exists: {output}")
    labels = (args.old_label, args.new_label)
    for label in labels:
        if label is not None and (not label.strip() or not label.isprintable()):
            parser.error("version labels must be nonempty, printable text on one line")

    try:
        compose(inputs, output, labels)
    except (OSError, ValueError, subprocess.CalledProcessError) as error:
        print(f"Comparison failed: {error}", file=sys.stderr)
        return 1
    except KeyboardInterrupt:
        print("Comparison interrupted", file=sys.stderr)
        return 130
    print(f"Saved {output} ({output.stat().st_size:,} bytes)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
