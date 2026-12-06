import cv2
import numpy as np

# Color range for the golf ball used

# # Pink ball
LOWER = np.array([163, 100, 100])
UPPER = np.array([179, 255, 255])

# Orange ball
# LOWER = np.array([0, 120, 120])
# UPPER = np.array([12, 255, 255])


MIN_DIAMETER = 35   #pixels
MAX_DIAMETER = 110

def detect_ball(frame):
    hsv = cv2.cvtColor(frame,cv2.COLOR_BGR2HSV)

    mask = cv2.inRange(hsv, LOWER, UPPER)
    # cv2.imshow("Masque", mask)
    # cv2.waitKey(0)

    contours,_ = cv2.findContours(
        mask,
        cv2.RETR_EXTERNAL,
        cv2.CHAIN_APPROX_SIMPLE)

    contours = sorted(contours, key=cv2.contourArea, reverse = True)

    for ball in contours:

        (x, y), radius = cv2.minEnclosingCircle(ball)
        if 2*radius < MIN_DIAMETER:
            continue

        area = cv2.contourArea(ball)
        circle_area = np.pi * radius**2
        
        if circle_area == 0:
            continue

        fill_ratio = area/circle_area

        if fill_ratio < 0.5:
            continue

        return x, y, radius


    return None



def convert_pos(x_p, y_p, x0, y0, radius_p):

    diameter_p = 2*radius_p
    diameter_m = 42.54

    scale = diameter_p/diameter_m

    x = (x_p-x0)/scale
    y = (y0 - y_p)/scale

    return x, y


def detect_movement(positions, min_dist):

    for index, x, y in positions:
        
        dist = np.hypot(x, y)
                                                                                              
        if dist > min_dist :
            return index 

    return None





