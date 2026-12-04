import cv2, os
from itertools import count

from src.detection import detect_ball, convert_pos, detect_movement
from src.video import get_video_info, select_video, open_video
from src.speed_calculation import calculate_initial_speed
from src.trajectory_calculation import predict_trajectory
from src.ui.main_window import *
import ctypes

def main():
    try:
        ctypes.windll.shcore.SetProcessDpiAwareness(2)
    except Exception:
        pass

    root = tk.Tk()
    root.title("Analyse Golf")
    root.config(bg="#f5f0e6")
    root.geometry("1400x1100")

    window = MainWindow(root,analyse_video)
    window.pack(fill="both", expand=True)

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
                if reference is not None:
                    start = frame_index - step
                break

            
            if reference is None:
                reference = result

            else:
                x_p, y_p,_ = result
                x_i, y_i,_ = reference

                pos_px = [frame_index, x_p - x_i, y_p - y_i]
                    
                if detect_movement([pos_px], 45) is not None:
                    start = frame_index - step
                    break


            if not all(video.grab() for _ in range(step -1)):
                break
           
        if reference is None:
            raise ValueError("Aucune balle détectée")

        if start is None:
            raise ValueError("Aucun mouvement détecté")

        x_i, y_i, _ = reference
        previous = None
        origin = None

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

            if (
                x_p + radius_p >= width  
                or x_p - radius_p <= 0      
                or y_p + radius_p >= height 
                or y_p - radius_p <= 0 
                ):
                break

            if origin is None:
                pos_px = (frame_index, x_p-x_i, y_p-y_i)

                if detect_movement([pos_px], 45) is None:
                    previous = (frame_index, result)
                    continue

                if previous is None or previous[0] != frame_index -1:
                    raise ValueError("Balle introuvable avant le mouvement")

                previous_frame, origin = previous
                useful_pos.append((previous_frame, 0.0, 0.0))
           
            x, y = convert_pos(x_p, y_p, *origin)
            useful_pos.append((frame_index, x, y))

    finally:
        video.release()

    if not useful_pos:
        raise ValueError("Aucun mouvement d�tect�")

    if len(useful_pos) < 3:
        raise ValueError("Pas assez de positions pour calculer la trajectoire")

 
    initial_speed = calculate_initial_speed(useful_pos, fps)
    trajectory = predict_trajectory(useful_pos, fps)
    distance = trajectory[-1,1]/914.4

   

    return initial_speed, distance, trajectory



if __name__ == "__main__":
    main()