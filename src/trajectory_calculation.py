import numpy as np



def predict_trajectory(positions, fps, t_max = 1000):

   
    time,x_data,y_data = np.asarray(positions, dtype=float).T

    t = (time - time[0])
    dt = 1/fps

    g = 9810
    rho = 1.225e-9
    m = 0.046 
    d = 42.54
    cd = 0.4
    A = np.pi*(d/2)**2
    k = (rho*cd*A)/(2*m)

    
    t_fit = t[1:] - t[-1]

    vx0,_ = np.polyfit(t_fit , x_data[1:], 1)
    vy0,_ = np.polyfit(t_fit , y_data[1:] + 0.5*g*t_fit**2, 1)

    v = np.hypot(vx0, vy0)

    ax = -k*v*vx0
    ay = -g - k*v*vy0

    vx_last,_ = np.polyfit(t_fit , x_data[1:] -0.5*ax*t_fit**2 , 1)
    vy_last,_ = np.polyfit(t_fit , y_data[1:] - 0.5*ay*t_fit**2, 1)


    vx = vx_last
    vy = vy_last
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



