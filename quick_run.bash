echo "Listing all cameras here"
v4l2-ctl --list-devices

echo "Running flattened camera feed"
python3 capture_undistorted_video.py --cam_id "${1:-2}" --calib_file calibs/see3cam_cameraParams_cam2_original.json

