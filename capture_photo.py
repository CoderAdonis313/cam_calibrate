#! /usr/bin/env python3
import cv2
from pathlib import Path
from time import time_ns, time
from argparse import ArgumentParser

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
parser.add_argument('--res', nargs=2, type=int, metavar=('WIDTH', 'HEIGHT'), default=[1280, 720], help='Target resolution (e.g., --res 1920 1080)')
args = parser.parse_args()


CAM_ID = args.cam_id
RES = tuple(args.res)
OUTPUT_FOLDER = 'capture_photos'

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

while True:
    ret, frame = cam.read()
    if not ret or frame is None:
        print("Dropped/corrupt frame")
        continue

    # Display the captured frame
    cv2.imshow(window_name, frame)

    key = cv2.waitKey(1) & 0xFF

    # Press 's' to capture photo
    if key == ord('s'):
        tstamp = str(int(time() * 1000))
        fname = str(fpath / f'capture_{tstamp}.png')
        cv2.imwrite(fname, frame)
        print('Saved file: ', fname)
    # Press 'q' to exit the loop
    elif key == ord('q'):
        break

# Release the capture objects
cam.release()
cv2.destroyAllWindows()
