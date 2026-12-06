# Camera calibration and undistortion

Tools for collecting calibration images and using camera intrinsics to undistort a live feed. The included SEE3CAM calibrations were made with MATLAB Camera Calibrator and exported to OpenCV-compatible JSON.

[![ChArUco board corner detection](media/charuco-calibration.webp)](media/charuco-calibration.mp4)

*[Watch the ChArUco corner-detection demonstration](media/charuco-calibration.mp4). The clip shows a separate manual calibration workflow; it is not a recording of MATLAB Camera Calibrator.*

## Distorted and undistorted images

The original capture shows the wide-angle camera's barrel distortion. The second image applies the included camera 2 calibration using OpenCV, shows the curved boundary on an expanded canvas, and crops 10% from each side.

| Original capture | Undistorted example |
| --- | --- |
| ![Barrel-distorted view of the lab](media/distorted-example.webp) | ![Rectified lab view with a curved image boundary](media/undistorted-example.webp) |

The second pair shows a frame from the robot-tracking footage:

| Original tracking frame | Undistorted tracking frame |
| --- | --- |
| ![Distorted tracking frame](media/tracking-distorted.webp) | ![Undistorted tracking frame](media/tracking-undistorted.webp) |

The examples apply `see3cam_cameraParams_cam2_original.json` for illustration. The source cameras have not been confirmed to match that calibration, and the model does not reliably invert the outer image boundary. Edge artifacts should not be interpreted as an accurate reconstruction. For measurements, use calibration parameters obtained for the same physical camera and image resolution.

## Video comparison

These animated previews show the same three-second segment before and after applying the camera 2 calibration. Click either preview to open the video player.

| Original | Undistorted |
| --- | --- |
| [![Animated preview of the original tracking clip](media/tracking-distorted-preview.gif)](media/tracking-distorted.mp4) | [![Animated preview of the undistorted tracking clip](media/tracking-undistorted-preview.gif)](media/tracking-undistorted.mp4) |

The corrected clip uses the expanded canvas and a 10% horizontal crop on each side. It retains the original 15 FPS and does not include audio.

## Workflow

1. Capture a calibration board at varied positions and angles with `capture_photo.py`, or record a video and sample frames with `frames_extractor.py`.
2. Calibrate the camera in MATLAB Camera Calibrator and export the camera parameters to a MAT file.
3. Run `sessions/convert_mat_to_opencv_format.m` in MATLAB, select the MAT file containing `cameraParams`, and save the JSON.
4. Use that JSON with `capture_undistorted_video.py` to preview or record the corrected feed.

## Requirements

- Python 3, OpenCV with GUI support (`opencv-python`), and NumPy.
- Linux with a V4L2 camera for the capture scripts. `v4l2-ctl` helps identify devices and their supported formats.
- MATLAB with Camera Calibrator and its camera-calibration functions to generate and export new calibrations. The included JSON files can be used without MATLAB.

```bash
python3 -m pip install opencv-python numpy
v4l2-ctl --list-devices
v4l2-ctl --device=/dev/video2 --list-formats-ext
```

Replace the device number in the examples with your camera's ID.

## Python scripts

- `capture_photo.py` captures still images from a V4L2 camera.
- `frames_extractor.py` samples frames from a recorded video.
- `capture_undistorted_photo.py` captures or processes a photo with calibration parameters.
- `capture_undistorted_video.py` previews or records an undistorted camera feed or video.
- `undistort_full_image.py` undistorts a photo on an expanded canvas and optionally crops its sides.
- `undistort_full_video.py` applies the same expanded view and crop to a video.

## Capture calibration photos

```bash
python3 capture_photo.py --cam_id 2 --res 1920 1080
```

Press **s** to save a PNG to `~/capture_photos`, and **q** to quit. Check the printed actual resolution; it may differ from the requested setting.

To extract images from an existing video:

```bash
python3 frames_extractor.py path/to/video.mp4 --interval 1.0
```

The interval is in seconds. Frames are saved in a new directory beside the video; use a positive interval and move or rename any previous output directory before repeating the extraction.

## Preview an undistorted feed

```bash
python3 capture_undistorted_video.py --cam_id 2 \
  --calib calibs/see3cam_cameraParams_cam2_original.json
```

Press **q** to quit. Add `--save` to write an MP4 under `~/capture_videos`. The script requests 30 FPS from the camera but writes video at a fixed 20 FPS, so recorded playback timing may differ from real time.

The script uses OpenCV's optimal new camera matrix with `alpha=0` and remaps each frame. Use the calibration for the correct physical camera and capture resolution; the supplied JSON files are for **1920 × 1080**. Verify that the camera actually opens at that resolution before relying on the corrected image.

## Rectify an image or video

To create an expanded view like the example above:

```bash
python3 undistort_full_image.py --input path/to/photo.png \
  --calib calibs/see3cam_cameraParams_cam2_original.json

python3 undistort_full_video.py --input path/to/video.mp4 \
  --calib calibs/see3cam_cameraParams_cam2_original.json
```

Outputs go to `~/capture_photos` and `~/capture_videos`, respectively. Both commands crop 10% of the expanded width from each side; use `--crop-horizontal 0` for the full width, or `--output` to choose a different destination. The video tool retains the input frame rate but does not copy audio.

## Included calibration data

| Calibration | Mean reprojection error | File |
| --- | ---: | --- |
| SEE3CAM 1 | 0.190 px | [`calibs/see3cam_cameraParams_cam1.json`](calibs/see3cam_cameraParams_cam1.json) |
| SEE3CAM 2, original | 0.194 px | [`calibs/see3cam_cameraParams_cam2_original.json`](calibs/see3cam_cameraParams_cam2_original.json) |

The JSON files include the camera matrix, OpenCV distortion coefficients and image size. The reported errors come from the saved MATLAB calibrations, not a new evaluation. MATLAB sessions and parameters are in `sessions/`; Vicon camera, system and object configurations are in `vicon_calibration_data/`.
