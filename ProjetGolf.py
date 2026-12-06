import cv2
from itertools import count

from src.detection import detect_ball, convert_pos, detect_movement
from src.video import get_video_info, open_video
from src.speed_calculation import calculate_initial_speed, calculate_launch_angle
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
    start = None

    video = open_video(path)
    
    useful_pos = []

    if video is None:
        raise ValueError("Impossible d'ouvrir la vidéo")

    try: 
        fps, frame_count, height, width = get_video_info(video)
        step = 10
        reference = None
        previous = None
        previous_timestamp = None

        for frame_index in count(0,step):
            read,frame = video.read()

            if not read:
                break
            timestamp = video.get(cv2.CAP_PROP_POS_MSEC)

            result = detect_ball(frame)

            if result is None:
                if reference is not None:
                    start = frame_index - step
                    start_timestamp = previous_timestamp
                break

            
            if reference is None:
                reference = result

            else:
                x_p, y_p,_ = result
                x_i, y_i,_ = reference

                pos_px = [frame_index, x_p - x_i, y_p - y_i]
                    
                if detect_movement([pos_px], 10) is not None:
                    start = frame_index - step
                    start_timestamp = previous_timestamp
                    break

            previous = (frame_index, result, timestamp/1000)
            previous_timestamp = timestamp

            if not all(video.grab() for _ in range(step -1)):
                break
           
        if reference is None:
            raise ValueError("Aucune balle détectée")

        if start is None:
            raise ValueError("Aucun mouvement détecté")

        x_i, y_i, _ = reference
        origin = None

        set_video_start = max(0, start_timestamp -100)

        if not video.set(cv2.CAP_PROP_POS_MSEC, set_video_start):
            raise ValueError("Impossible de reporsitionner la vidéo")
           
        
        for frame_index in count(start):
            read, frame = video.read()

            if not read:
                break

            timestamp = video.get(cv2.CAP_PROP_POS_MSEC) / 1000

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

                if detect_movement([pos_px], 20) is None:
                    previous = (frame_index, result, timestamp)
                    continue

                if previous is None:
                    raise ValueError("Balle introuvable avant le mouvement")

                previous_frame, origin, previous_time = previous
                useful_pos.append((previous_time, 0.0, 0.0))
           
            x, y = convert_pos(x_p, y_p, *origin)
            useful_pos.append((timestamp, x, y))
                        

    finally:
        video.release()


    if not useful_pos:
        raise ValueError("Aucun mouvement détecté")

    if len(useful_pos) < 3:
        raise ValueError("Pas assez de positions pour calculer la trajectoire")

 
    initial_speed, vx0, vy0 = calculate_initial_speed(useful_pos, fps)
    launch_angle = calculate_launch_angle(vx0, vy0)

    trajectory = predict_trajectory(useful_pos, fps)
    distance = trajectory[-1,1]/914.4


    return initial_speed, distance, trajectory, launch_angle, len(useful_pos)



if __name__ == "__main__":
    main()