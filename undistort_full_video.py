#!/usr/bin/env python3
"""Undistort a video on an expanded canvas with a horizontal crop."""

import argparse
import json
import math
from pathlib import Path

import cv2
import numpy as np

from undistort_full_image import create_full_image_maps, remap_full_image


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=Path, required=True, help="Original video")
    parser.add_argument("--calib", type=Path, required=True, help="OpenCV calibration JSON")
    parser.add_argument("--output", type=Path, help="Output MP4 (default: ~/capture_videos/<input>_rectified.mp4)")
    parser.add_argument("--crop-horizontal", type=float, default=0.1,
                        help="Fraction of width to crop from each side (default: 0.1)")
    parser.add_argument("--fps", type=float, help="Output frame rate (default: input frame rate)")
    args = parser.parse_args()
    if not 0 <= args.crop_horizontal < 0.5:
        parser.error("--crop-horizontal must be at least 0 and less than 0.5")
    if args.fps is not None and (not math.isfinite(args.fps) or args.fps <= 0):
        parser.error("--fps must be positive and finite")

    output = args.output or Path.home() / "capture_videos" / f"{args.input.stem}_rectified.mp4"
    if args.input.resolve() == output.resolve():
        parser.error("Output must be different from the input video")
    with args.calib.open() as calibration_file:
        calibration = json.load(calibration_file)
    camera_matrix = np.asarray(calibration["camera_matrix"], dtype=np.float64)
    distortion = np.asarray(calibration["distortion_coefficients"], dtype=np.float64)

    capture = cv2.VideoCapture(str(args.input))
    if not capture.isOpened():
        parser.error(f"Cannot open video: {args.input}")
    writer = None
    try:
        ok, first_frame = capture.read()
        if not ok or first_frame is None:
            parser.error("Cannot read the first video frame")
        height, width = first_frame.shape[:2]
        expected = tuple(calibration["img_size"])
        if (width, height) != expected:
            parser.error(f"Video is {width}x{height}; calibration expects {expected[0]}x{expected[1]}")
        fps = args.fps if args.fps is not None else capture.get(cv2.CAP_PROP_FPS)
        if not math.isfinite(fps) or fps <= 0:
            parser.error("Cannot determine input frame rate; supply --fps")
        try:
            maps = create_full_image_maps(width, height, camera_matrix, distortion)
        except ValueError as error:
            parser.error(str(error))
        map_height, map_width = maps[2].shape
        crop = int(map_width * args.crop_horizontal)
        # Common MP4 encoders require even dimensions; remove at most one
        # additional pixel from the right and bottom to avoid silent truncation.
        output_width = (map_width - 2 * crop) // 2 * 2
        output_height = map_height // 2 * 2
        if output_width < 2 or output_height < 2:
            parser.error("Crop leaves a video too small to encode")
        output.parent.mkdir(parents=True, exist_ok=True)
        writer = cv2.VideoWriter(str(output), cv2.VideoWriter_fourcc(*"mp4v"), fps,
                                 (output_width, output_height))
        if not writer.isOpened():
            raise RuntimeError(f"Cannot open video writer: {output}")

        frame = first_frame
        count = 0
        while frame is not None:
            if frame.shape[:2] != (height, width):
                raise RuntimeError("Video frame dimensions changed during decoding")
            result = remap_full_image(frame, maps)
            writer.write(result[:output_height, crop:crop + output_width])
            count += 1
            ok, frame = capture.read()
            if not ok:
                break
        print(f"Saved {count} frames at {fps:g} FPS ({output_width}x{output_height}) to {output}")
    finally:
        capture.release()
        if writer is not None:
            writer.release()


if __name__ == "__main__":
    main()
