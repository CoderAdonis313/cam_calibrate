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
parser.add_argument('--save', action='store_true', help='specify explicitly to save video')
parser.add_argument('--calib', required=True, help='Specify which calib file to use from calib folder here')
parser.add_argument('--fps', default=30, type=int, help="Specify fps of camera")
parser.add_argument('--input', type=str, help='specify video file')
args = parser.parse_args()

K_file = None
with open(args.calib) as f:
    K_file = json.load(f)

CAM_ID = args.cam_id
width, height = K_file["img_size"]
RES = (width, height)
OUTPUT_FOLDER = 'capture_videos'
FPS = args.fps
cam = None

if args.input:
    cam = cv2.VideoCapture(args.input)
else:
    cam = cv2.VideoCapture(CAM_ID, cv2.CAP_V4L2)
    cam.set(cv2.CAP_PROP_FOURCC, cv2.VideoWriter_fourcc(*'YUYV')) # type: ignore
    cam.set(cv2.CAP_PROP_FRAME_WIDTH, RES[0])
    cam.set(cv2.CAP_PROP_FRAME_HEIGHT, RES[1])
    cam.set(cv2.CAP_PROP_FPS, FPS)
    cam.set(cv2.CAP_PROP_BUFFERSIZE, 1)

if not cam.isOpened():
    raise RuntimeError("Could not open camera")

# Get the default frame width and height
frame_width = int(cam.get(cv2.CAP_PROP_FRAME_WIDTH))
frame_height = int(cam.get(cv2.CAP_PROP_FRAME_HEIGHT))

# Define the codec and create VideoWriter object
if args.save:
    writer_fourcc = cv2.VideoWriter_fourcc(*'mp4v') #type: ignore
    tstamp = str(int(time() * 1000))
    fpath = Path.home() / OUTPUT_FOLDER
    fpath.mkdir(exist_ok=True, parents=True)
    fname = str(fpath / f'capture_{tstamp}.mp4')
    out = cv2.VideoWriter(fname, writer_fourcc, 20.0, (frame_width, frame_height))
    print('Saved file: ', fname)

print("Actual Resolution:", int(cam.get(cv2.CAP_PROP_FRAME_WIDTH)), int(cam.get(cv2.CAP_PROP_FRAME_HEIGHT)))
print("Actual FPS:", cam.get(cv2.CAP_PROP_FPS))

window_name = 'Camera capture'
cv2.namedWindow(window_name, cv2.WINDOW_NORMAL)
cv2.resizeWindow(window_name, 1280, 720)

##################################### COMPUTE UNDISTORTION #######################
K = np.array(K_file["camera_matrix"], dtype=np.float64)
distCoeffs = np.array(K_file["distortion_coefficients"], dtype=np.float64)

K_new, roi = cv2.getOptimalNewCameraMatrix(
    K, distCoeffs, RES, alpha=0, newImgSize=RES
)

map1, map2 = cv2.initUndistortRectifyMap(
    K, distCoeffs, None, K_new, RES, cv2.CV_16SC2
)


while True:
    ret, frame = cam.read()
    if not ret or frame is None:
        print("Dropped/corrupt frame")
        continue

    # Undistort
    frame_undistort = cv2.remap(frame, map1, map2, interpolation=cv2.INTER_LINEAR)

    # Write the frame to the output file
    if args.save:
        out.write(frame_undistort)    #type: ignore

    # Display the captured frame_undistort
    cv2.imshow(window_name, frame_undistort)

    # Press 'q' to exit the loop
    if cv2.waitKey(1) == ord('q'):
        break

# Release the capture and writer objects
cam.release()
if args.save:
    out.release()
cv2.destroyAllWindows()
