import numpy as np

def instantaneous_speed(pos1, pos2, fps):
    frame1, x1, y1 = pos1
    frame2, x2, y2 = pos2

    dx = x2 - x1
    dy = y2 - y1

    dt = (frame2 - frame1)/fps

    speed = np.sqrt(dx**2 + dy**2)/dt


    return speed


def calculate_initial_speed(positions, fps):

    index,x_data,y_data = np.asarray(positions[1:], dtype=float).T

    t = (index - index[0])/fps

    gravity = 9810


    vx0,_ = np.polyfit(t,x_data,1)
    vy0,_ = np.polyfit(t,y_data + 0.5*gravity*t**2,1)

    v0 = np.hypot(vx0, vy0)

    v0_kmh = v0 * 0.0036

   
    return v0_kmh