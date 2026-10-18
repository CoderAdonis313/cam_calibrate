import argparse
from pathlib import Path

import cv2


def extract_frames(video_path, interval):
    video_path = Path(video_path)
    output_dir = video_path.parent / f"{video_path.stem}_frames"

    cap = cv2.VideoCapture(str(video_path))
    if not cap.isOpened():
        raise RuntimeError(f"Cannot open video: {video_path}")

    try:
        fps = cap.get(cv2.CAP_PROP_FPS)
        if not (0 < fps < float("inf")):
            raise RuntimeError("Cannot determine the video's frame rate.")

        # Create a new folder; avoid overwriting an earlier extraction.
        output_dir.mkdir(parents=True, exist_ok=False)

        frame_index = 0
        saved = 0
        next_save_time = 0.0

        while True:
            ok, frame = cap.read()
            if not ok:
                break

            timestamp = frame_index / fps

            if timestamp >= next_save_time:
                filename = output_dir / (
                    f"frame_{saved:04d}_{timestamp:.2f}s.png"
                )
                if not cv2.imwrite(str(filename), frame):
                    raise RuntimeError(f"Failed to save: {filename}")

                if saved == 0:
                    height, width = frame.shape[:2]
                    print(f"Resolution: {width} x {height}")

                saved += 1
                next_save_time += interval

            frame_index += 1

        print(f"Saved {saved} frames to: {output_dir}")

    finally:
        cap.release()


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("video", help="Path to the recorded video")
    parser.add_argument(
        "--interval", type=float, default=1.0,
        help="Seconds between extracted frames (default: 1)"
    )
    args = parser.parse_args()

    # if not (0 < args.interval < float("inf")):
    #     parser.error("--interval must be a positive, finite number")

    extract_frames(args.video, args.interval)