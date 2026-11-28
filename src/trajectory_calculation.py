import numpy as np
import matplotlib.pyplot as plt



def predict_trajectory(positions, fps, t_max = 1000):

   
    index,x_data,y_data = np.asarray(positions, dtype=float).T

    t = (index - index[0])/fps
    dt = 1/fps

    y0 = y_data[0]

    gravity = 9810

    vx0,_ = np.polyfit(t[1:] , x_data[1:], 1)
    vy0_first,_ = np.polyfit(t[1:] , y_data[1:] + 0.5*gravity*t[1:]**2, 1)
    vy0_last = vy0_first - gravity * t[-1]

    y =0
    t_current = t[-1]+ dt

    predicted_pos = list(zip(t, x_data,y_data))

    while t_current <= t_max:
        elapsed_t = t_current - t[-1]

        x = x_data[-1] + vx0*elapsed_t
        y = y_data[-1] + vy0_last*elapsed_t - 0.5*gravity*elapsed_t**2


        predicted_pos.append((t_current, x,y))

        if y <= positions[0][2]:
            break

        t_current += dt

 
    return np.asarray(predicted_pos, dtype=float)



