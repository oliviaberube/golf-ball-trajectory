import numpy as np

def instantaneous_speed(pos1, pos2, fps):
    frame1, x1, y1 = pos1
    frame2, x2, y2 = pos2

    dx = x2 - x1
    dy = y2 - y1

    dt = (frame2 - frame1)/fps


    #error if dt <= 0

    speed = np.sqrt(dx**2 + dy**2)/dt


    return speed


def calculate_initial_speed(positions, fps):

    # if len(positions) <= 3:
    #    raise ValueError("Au moins 6 positions sont nécéssaires")

    speeds = []
    
    for i in range(2):

        speed = instantaneous_speed(positions[i], positions[i+1], fps)
        
        speeds.append(speed)

    v0 = np.mean(speeds)

    v0_kmh = v0 * 0.0036  


    return v0_kmh