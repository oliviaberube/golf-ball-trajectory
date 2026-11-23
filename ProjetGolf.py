import cv2, os
from itertools import count

from src.detection import detect_ball, convert_pos, detect_movement
from src.video import get_video_info, select_video, open_video
from src.speed_calculation import calculate_initial_speed
from src.trajectory_calculation import predict_trajectory, plot_trajectory
from src.ui.main_window import *

def main():
    root = tk.Tk()
    root.title("Analyse Golf")
    root.config(bg="#f5f0e6")
    root.geometry("1200x800")

    window = MainWindow(root,analyse_video)
    window.grid(row =0, column =0, sticky = "nsew")

    root.mainloop()



def analyse_video(path):
    
    video = open_video(path)
    
    useful_pos = []

    if video is None:
        raise ValueError("Impossible d'ouvrir la vidéo")

    try: 
        fps, frame_count, height, width = get_video_info(video)
        step = 10
        reference = None

        for frame_index in count(0,step):
            read,frame = video.read()

            if not read:
                break

            result = detect_ball(frame)

            if result is None:
                break
            else:
                if reference is not None:
                    _,origin = reference
                    x_p, y_p, radius_p = result
                    x, y = convert_pos(x_p,y_p,*origin)
                    
                    if detect_movement([(frame_index,x,y)]) is not None:
                        break

                reference = (frame_index, result)

            if not all(video.grab() for _ in range(step -1)):
                break
           
        if reference is None:
            raise ValueError("Aucune balle détectée")

        start, origin = reference

        if not video.set(cv2.CAP_PROP_POS_FRAMES, start):
            raise ValueError("Impossible de reporsitionner la vidéo")
           
        
        for frame_index in count(start):
            
            read, frame = video.read()
            if not read:
                break

            result = detect_ball(frame)

            if result is None:
                if useful_pos:
                    break
                continue
      
            x_p, y_p, radius_p = result

            if origin is None:
                origin = (x_p, y_p, radius_p)

            if (
                x_p + radius_p >= width  
                or x_p - radius_p <= 0      
                or y_p + radius_p >= height 
                or y_p - radius_p <= 0 
                ):
                break
           
            x, y = convert_pos(x_p, y_p, *origin)
            pos = (frame_index,x,y)

            if useful_pos or detect_movement([pos], min_dist =1) is not None:
                useful_pos.append((frame_index, x, y))


    finally:
        video.release()



    if not useful_pos:
        raise ValueError("Aucun mouvement détecté")

    if len(useful_pos) < 3:
        raise ValueError("Pas assez de positions pour calculer la trajectoire")

 
    initial_speed = calculate_initial_speed(useful_pos, fps)
    trajectory = predict_trajectory(useful_pos, fps)
    distance = trajectory[-1,1]/914.4

    


    return initial_speed, distance, trajectory



if __name__ == "__main__":
    main()