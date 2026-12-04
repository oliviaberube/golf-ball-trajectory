import numpy as np

def calculate_initial_speed(positions, fps):

    index,x_data,y_data = np.asarray(positions[1:], dtype=float).T

    t = (index - index[0])/fps

    gravity = 9810


    vx0,_ = np.polyfit(t,x_data,1)
    vy0,_ = np.polyfit(t,y_data + 0.5*gravity*t**2,1)

    v0 = np.hypot(vx0, vy0)

    v0_kmh = v0 * 0.0036
    vx0_kmh = vx0 * 0.0036
    vy0_kmh = vy0 * 0.0036

   
    return v0_kmh, vx0_kmh, vy0_kmh


def calculate_launch_angle(vx0, vy0):

    launch_angle = np.degrees(np.arctan(vy0/vx0))

    return launch_angle