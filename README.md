# Camera calibration and undistortion

Tools for collecting calibration images and using camera intrinsics to undistort a live feed. The included SEE3CAM calibrations were made with MATLAB Camera Calibrator and exported to OpenCV-compatible JSON.

[![ChArUco board corner detection](media/charuco-calibration.webp)](media/charuco-calibration.mp4)

*[Watch the ChArUco corner-detection demonstration](media/charuco-calibration.mp4). The clip shows a separate manual calibration workflow; it is not a recording of MATLAB Camera Calibrator.*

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
  --calib_file calibs/see3cam_cameraParams_cam2_original.json
```

Press **q** to quit. Add `--save` to write an MP4 under `~/capture_videos`. The script requests 30 FPS from the camera but writes video at a fixed 20 FPS, so recorded playback timing may differ from real time. `bash quick_run.bash 2` lists devices and starts the same preview using the camera 2 calibration.

The script uses OpenCV's optimal new camera matrix with `alpha=0` and remaps each frame. Use the calibration for the correct physical camera and capture resolution; the supplied JSON files are for **1920 × 1080**. Verify that the camera actually opens at that resolution before relying on the corrected image.

## Included calibration data

| Calibration | Mean reprojection error | File |
| --- | ---: | --- |
| SEE3CAM 1 | 0.190 px | [`calibs/see3cam_cameraParams_cam1.json`](calibs/see3cam_cameraParams_cam1.json) |
| SEE3CAM 2, original | 0.194 px | [`calibs/see3cam_cameraParams_cam2_original.json`](calibs/see3cam_cameraParams_cam2_original.json) |

The JSON files include the camera matrix, OpenCV distortion coefficients and image size. The reported errors come from the saved MATLAB calibrations, not a new evaluation. MATLAB sessions and parameters are in `sessions/`; Vicon camera, system and object configurations are in `vicon_calibration_data/`.
