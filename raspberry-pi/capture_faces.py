"""Builds the face dataset: press SPACE to save a photo, ESC to quit.

Photos go to dataset/<name>/ (the folder must exist and match NAME).
15-20 photos per person, with different angles, are enough.
"""
import sys
import cv2

name = sys.argv[1] if len(sys.argv) > 1 else 'Ruben'

cam = cv2.VideoCapture(0)
cv2.namedWindow("press space to take a photo", cv2.WINDOW_NORMAL)
cv2.resizeWindow("press space to take a photo", 500, 300)

img_counter = 0
while True:
    ret, frame = cam.read()
    if not ret:
        print("failed to grab frame")
        break
    cv2.imshow("press space to take a photo", frame)
    k = cv2.waitKey(1)
    if k % 256 == 27:
        # ESC pressed
        print("A sair do loop...")
        break
    elif k % 256 == 32:
        # SPACE pressed
        img_name = "dataset/" + name + "/image_{}.jpg".format(img_counter)
        cv2.imwrite(img_name, frame)
        print("{} written!".format(img_name))
        img_counter += 1

cam.release()
cv2.destroyAllWindows()
