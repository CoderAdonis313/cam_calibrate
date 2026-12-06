#!/usr/bin/env python3
"""Undistort a photo on an expanded canvas, preserving its curved footprint."""

import argparse
import json
from pathlib import Path

import cv2
import numpy as np


def create_full_image_maps(width, height, camera_matrix, distortion):

    # Find where every source image boundary pixel lands after undistortion.
    # Sampling the whole boundary accounts for extrema between the corners.
    x = np.arange(width, dtype=np.float64)
    y = np.arange(height, dtype=np.float64)
    boundary = np.concatenate((
        np.column_stack((x, np.zeros_like(x))),
        np.column_stack((np.full_like(y, width - 1), y)),
        np.column_stack((x[::-1], np.full_like(x, height - 1))),
        np.column_stack((np.zeros_like(y), y[::-1])),
    )).reshape(-1, 1, 2)
    criteria = (cv2.TERM_CRITERIA_MAX_ITER | cv2.TERM_CRITERIA_EPS, 100, 1e-10)
    if hasattr(cv2, "undistortPointsIter"):
        points = cv2.undistortPointsIter(
            boundary, camera_matrix, distortion, None, camera_matrix, criteria
        )
    else:
        points = cv2.undistortPoints(
            boundary, camera_matrix, distortion, P=camera_matrix, criteria=criteria
        )
    points = points.reshape(-1, 2)
    if not np.isfinite(points).all():
        raise ValueError("Calibration produced non-finite boundary coordinates")

    # Keep the original focal lengths and translate the principal point so the
    # entire undistorted boundary fits on a new, rectangular image canvas.
    lower = np.floor(points.min(axis=0)).astype(int) - 1
    upper = np.ceil(points.max(axis=0)).astype(int) + 1
    output_size = tuple((upper - lower + 1).tolist())
    if output_size[0] > 10 * width or output_size[1] > 10 * height:
        raise ValueError("Calibration produced an unexpectedly large output canvas")
    new_matrix = camera_matrix.copy()
    new_matrix[0, 2] -= lower[0]
    new_matrix[1, 2] -= lower[1]
    map_x, map_y = cv2.initUndistortRectifyMap(
        camera_matrix, distortion, None, new_matrix, output_size, cv2.CV_32FC1
    )
    mask = np.zeros((output_size[1], output_size[0]), dtype=np.uint8)
    polygon = np.rint(points - lower).astype(np.int32)
    cv2.fillPoly(mask, [polygon], 255)
    return map_x, map_y, mask


def remap_full_image(image, maps):
    map_x, map_y, mask = maps
    result = cv2.remap(
        image, map_x, map_y, cv2.INTER_LINEAR,
        borderMode=cv2.BORDER_CONSTANT, borderValue=(0, 0, 0),
    )
    result[mask == 0] = 0
    return result


def undistort_full_image(image, camera_matrix, distortion):
    height, width = image.shape[:2]
    return remap_full_image(image, create_full_image_maps(width, height, camera_matrix, distortion))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=Path, required=True, help="Original distorted photo")
    parser.add_argument("--calib", type=Path, required=True, help="OpenCV calibration JSON")
    parser.add_argument(
        "--output", type=Path,
        help="Output image path (default: ~/capture_photos/<input>_rectified.png)",
    )
    parser.add_argument(
        "--crop-horizontal", type=float, default=0.1,
        help="Fraction of image width to crop from both left and right (default: 0.1)",
    )
    args = parser.parse_args()
    if not 0 <= args.crop_horizontal < 0.5:
        parser.error("--crop-horizontal must be at least 0 and less than 0.5")

    image = cv2.imread(str(args.input), cv2.IMREAD_COLOR)
    image = cv2.resize(image, (1920, 1080))
    if image is None:
        parser.error(f"Cannot read input image: {args.input}")
    with args.calib.open() as calibration_file:
        calibration = json.load(calibration_file)
    height, width = image.shape[:2]
    expected_size = tuple(calibration["img_size"])
    if (width, height) != expected_size:
        parser.error(f"Image is {width}x{height}; calibration expects {expected_size[0]}x{expected_size[1]}")
    camera_matrix = np.asarray(calibration["camera_matrix"], dtype=np.float64)
    distortion = np.asarray(calibration["distortion_coefficients"], dtype=np.float64)
    try:
        result = undistort_full_image(image, camera_matrix, distortion)
    except ValueError as error:
        parser.error(str(error))
    crop_pixels = int(result.shape[1] * args.crop_horizontal)
    if crop_pixels:
        result = result[:, crop_pixels:-crop_pixels]
    output = args.output or Path.home() / "capture_photos" / f"{args.input.stem}_rectified.png"
    output.parent.mkdir(parents=True, exist_ok=True)
    if not cv2.imwrite(str(output), result):
        raise RuntimeError(f"Cannot write output image: {output}")
    print(f"Saved {result.shape[1]}x{result.shape[0]} image to {output}")


if __name__ == "__main__":
    main()
