#! /usr/bin/env python3
import cv2
from pathlib import Path
from time import time_ns, time
from argparse import ArgumentParser
import json
import numpy as np

# Open the default camera
print(
    """
    Fill out res 
    v4l2-ctl --list-devices
    v4l2-ctl --device=/dev/video0 --list-formats-ext
    Specify cam_id using v4l2-ctl
    Target resolution (e.g., --res 1920 1080)
    """
)
print('################################ PLEASE SET CAM ID FOR PROPER VIDEO #############################')

parser = ArgumentParser()
parser.add_argument('--cam_id', default=0, type=int, help='Specify cam_id using v4l2-ctl')
parser.add_argument('--calib', required=True, help='Specify which calib file to use from calib folder here')
parser.add_argument('--input', type=str, help='specify photo file')
args = parser.parse_args()

K_file = None
with open(args.calib) as f:
    K_file = json.load(f)

CAM_ID = args.cam_id
width, height = K_file["img_size"]
RES = (width, height)
OUTPUT_FOLDER = 'capture_photos'
cam = None

if args.input:
    cam = cv2.VideoCapture(args.input)
else:
    cam = cv2.VideoCapture(CAM_ID, cv2.CAP_V4L2)
    cam.set(cv2.CAP_PROP_FRAME_WIDTH, RES[0])
    cam.set(cv2.CAP_PROP_FRAME_HEIGHT, RES[1])
    cam.set(cv2.CAP_PROP_BUFFERSIZE, 1)

if not cam.isOpened():
    raise RuntimeError("Could not open camera")

# Get the default frame width and height
frame_width = int(cam.get(cv2.CAP_PROP_FRAME_WIDTH))
frame_height = int(cam.get(cv2.CAP_PROP_FRAME_HEIGHT))

# Define the codec and create VideoWriter object
fpath = Path.home() / OUTPUT_FOLDER
fpath.mkdir(exist_ok=True, parents=True)

print("Actual Resolution:", int(cam.get(cv2.CAP_PROP_FRAME_WIDTH)), int(cam.get(cv2.CAP_PROP_FRAME_HEIGHT)))

window_name = 'Camera capture'
cv2.namedWindow(window_name, cv2.WINDOW_NORMAL)
cv2.resizeWindow(window_name, 1280, 720)

##################################### COMPUTE UNDISTORTION #######################
K = np.array(K_file["camera_matrix"], dtype=np.float64)
distCoeffs = np.array(K_file["distortion_coefficients"], dtype=np.float64)

K_new, roi = cv2.getOptimalNewCameraMatrix(
    K, distCoeffs, RES, alpha=1, newImgSize=RES
)

map1, map2 = cv2.initUndistortRectifyMap(
    K, distCoeffs, None, K_new, RES, cv2.CV_16SC2
)

while True:
    ret, frame = cam.read()
    if not ret or frame is None:
        print("Dropped/corrupt frame")
        if args.input:
            break
        else:
            continue

    # Undistort
    frame_undistort = cv2.remap(frame, map1, map2, interpolation=cv2.INTER_LINEAR)

    # Display the captured frame
    cv2.imshow(window_name, frame_undistort)

    key = cv2.waitKey(1) & 0xFF

    # Press 's' to capture photo
    if key == ord('s') or args.input:
        tstamp = str(int(time() * 1000))
        fname = str(fpath / f'capture_{tstamp}.png')
        cv2.imwrite(fname, frame_undistort)
        print('Saved file: ', fname)

    # Press 'q' to exit the loop
    elif key == ord('q'):
        break

# Release the capture objects
cam.release()
cv2.destroyAllWindows()
