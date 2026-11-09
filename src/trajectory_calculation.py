import numpy as np
import matplotlib.pyplot as plt

def predict_trajectory(positions, fps, t_max = 60):

   
    index,x_data,y_data = np.asarray(positions, dtype=float).T

    y_data = -y_data
    y0 = y_data[0]

    t = (index - index[0])/fps
    dt = 1/fps
        
    coeff_x = np.polyfit(t,x_data,deg =1)
    coeff_y = np.polyfit(t,y_data,deg=2)

    px = np.poly1d(coeff_x)
    py = np.poly1d(coeff_y)


    t_current = t[-1]
    t_pred, x_pred, y_pred = [],[],[]

    while t_current < t_max :
        t_current += dt

        y_current = py(t_current)

        if y_current <= y0:
            break

        t_pred.append(t_current)
        x_pred.append(px(t_current))
        y_pred.append(y_current)

    # if t_max:  msg indicating 
       

    t_tot = np.concatenate([t, t_pred])
    x_tot = np.concatenate([x_data, x_pred])
    y_tot = np.concatenate([y_data, y_pred])

    total_trajectory = np.column_stack([t_tot, x_tot, y_tot])

    return total_trajectory 


def plot_trajectory(trajectory,invert_y = True):
    t, x, y = trajectory.T

    if invert_y:
        y = -y

    plt.figure(figsize = (10,5))
    plt.plot(x, y, 'o', color= 'tab:blue')

    plt.xlabel('x (mm)')
    plt.ylabel('y (mm)')
    plt.title('Trajectoire de la balle de golf')

    # if invert_y:
    #     plt.gca().invert_yaxis()
   # plt.legend()
    plt.grid(True, alpha =0.3)
    plt.show()

