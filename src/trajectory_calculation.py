import numpy as np
import matplotlib.pyplot as plt



def predict_trajectory(positions, fps, t_max = 1000):

   
    index,x_data,y_data = np.asarray(positions, dtype=float).T

    t = (index - index[0])/fps
    dt = 1/fps


    g = 9810
    rho = 1.225e-9
    m = 0.003    
    d = 42.67
    cd = 0.51
    A = np.pi*(d/2)**2
    k = (rho*cd*A)/(2*m)

    vx0,_ = np.polyfit(t[1:] , x_data[1:], 1)
    vy0_first,_ = np.polyfit(t[1:] , y_data[1:] + 0.5*g*t[1:]**2, 1)
    vy0_last = vy0_first - g * t[-1]

    vx = vx0
    vy = vy0_last
    x = x_data[-1]
    y = y_data[-1]
    t_current = t[-1]+ dt

    predicted_pos = list(zip(t, x_data,y_data))

    while t_current <= t_max:
        
        v = np.hypot(vx,vy)
        
        ax = -k*v*vx
        ay = -g -k*v*vy

        x = x + vx*dt + 0.5*ax*dt**2
        y = y + vy*dt + 0.5*ay*dt**2

        vx = vx + ax*dt
        vy = vy + ay*dt


        predicted_pos.append((t_current, x,y))

        if y <= y_data[1]:
            break

        t_current += dt

 
    return np.asarray(predicted_pos)



