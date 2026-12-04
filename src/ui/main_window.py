from re import S
import tkinter as tk
from cv2 import NONE_POLISHER
import numpy as np
from tkinter import filedialog, ttk
import customtkinter as ctk
from queue import Empty, SimpleQueue
from threading import Thread
from matplotlib import animation
from matplotlib.pyplot import Figure
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg

BEIGE = "#f5f0e6"
WHITE = "#FFFFFF"
BROWN = "#C8B48A"
DARK_GREEN = "#1e3b2f"

FONT_FAMILY = "ARIAL"

TITLE_FONT = (FONT_FAMILY, 40, "bold")
SUBTITLE_FONT = (FONT_FAMILY, 15)
BUTTON_FONT = (FONT_FAMILY, 20, "bold")
INSTRCUTIONS_FONT = (FONT_FAMILY, 15)
INSTRUCTIONS_TITLE_FONT = (FONT_FAMILY, 20, "bold")
ANALYSIS_MSG_FONT = (FONT_FAMILY, 30, "bold")
PLOT_FONT = (FONT_FAMILY, 20, "bold")

BUTTON_STYLE = {
    "corner_radius" : 15,
    "bg_color" : BEIGE,
    "fg_color" : DARK_GREEN,
    "hover_color" : BROWN,
    "text_color" : WHITE,
    "font" : BUTTON_FONT,
    "width" : 300,
    "height" : 40
    }

TITLE_STYLE = {
    "text_color" : WHITE,
    "font" : TITLE_FONT,
    }

SUBTITLE_TITLE = {
    "text_color" : BROWN,
    "font" : SUBTITLE_FONT,
    }

INSTRUCTIONS_STYLE = {
    "text_color" : DARK_GREEN,
    "font" : INSTRCUTIONS_FONT,
    "anchor" : "w",
    "justify" : "left"
    }


def select_video(parent = None):

    filetypes = (
        ("Video file", "*mov *mp4 *avi"),
        ("All files", "*.")
    )

    return filedialog.askopenfilename(
        parent = parent,
        title="Sélectionnez un fichier",
        initialdir = "/" ,
        filetypes = filetypes)


def plot(trajectory, parent = None):

    t ,x, y = trajectory.T 

    x_m = x/1000
    y_m = y/1000

    times = np.linspace(t[0],t[-1],46)
    x_anim = np.interp(times,t, x_m)
    y_anim = np.interp(times, t, y_m)


    figure = Figure(figsize=(10.5,3.5),dpi=100,facecolor= WHITE)
    ax = figure.add_subplot(1, 1, 1, aspect = 'auto' )


    ax.plot(x_m, y_m, c = DARK_GREEN, linewidth =2.5)
    ax.set_title("Trajectoire de la balle", 
                 font = FONT_FAMILY,  fontweight = "bold",
                 fontsize = 20, c = DARK_GREEN,
                 verticalalignment='bottom', pad = 15)
    ax.set_xlabel("Distance horizontale (m)")
    ax.xaxis.label.set_color(DARK_GREEN)

    ax.set_ylabel("Hauteur (m)")
    ax.yaxis.label.set_color(DARK_GREEN)

    ax.spines["top"].set_visible("False")
    ax.spines["right"].set_visible("False")

    ax.grid(alpha = 0.3)
    ax.set_axisbelow(True)
    ax.set_facecolor(WHITE)
    

    ball, = ax.plot([x_anim[0]], [y_anim[0]], c = BROWN , marker ='o', markersize = 8)

    def animate_func(i):
        ball.set_data([x_anim[i]], [y_anim[i]])

    figure.tight_layout()
    canvas = FigureCanvasTkAgg(figure,master = parent)

    anim = animation.FuncAnimation(figure ,animate_func, frames= len(times) , interval = 100)

    canvas.draw()
    graph = canvas.get_tk_widget()
    graph.configure(background = WHITE)
    graph.pack(padx=20, pady = 20)

    return canvas, anim

    

class MainWindow(ttk.Frame):


    def __init__(self, root, analyse_video):
        super().__init__(root)
        
        for col in range(4):
            self.columnconfigure(col, weight=1, uniform = "columns")

        self.analyse_video = analyse_video
        self.resultats = SimpleQueue()
        self.animation = None
        self.trajectory = None

        style = ttk.Style(self)
        style.theme_use("clam")
        style.configure("golf.TFrame", background = BEIGE)
        self.configure(style="golf.TFrame")

        self.title_frame = ctk.CTkFrame(self, fg_color = DARK_GREEN)
        ctk.CTkLabel(self.title_frame, text="Analyse de trajectoire de golf", **TITLE_STYLE).pack(pady = (10,0))
        ctk.CTkLabel(self.title_frame, text="Mesure de la vitesse et de la trajectoire par analyse vidéo", **SUBTITLE_TITLE).pack(pady = 10)
        self.title_frame.grid(row=0, column=0, columnspan=4,
            pady = (0,60),
            sticky="ew")
       

        self.video_button = ctk.CTkButton(
            self,
            text = "Sélectionnez une vidéo",
            command = self.choose_video,
            **BUTTON_STYLE
            )
        self.video_button.grid(row=2, column = 1, columnspan=2 , pady =20)


        self.instructions_frame = ctk.CTkFrame(self, corner_radius = 15, fg_color = WHITE, bg_color = BEIGE)
        self.instructions_title = ctk.CTkLabel(self.instructions_frame , text="Instructions", text_color = DARK_GREEN, font=INSTRUCTIONS_TITLE_FONT, anchor ="w")
        self.instructions_title.pack(padx = (15,15), pady = (10,20), fill="x")

        self.instructions_msg = ctk.CTkLabel(self.instructions_frame,
                                             text=("• Minimum 120 fps\n\n"
                                                   "• Résolution minimale de 720p\n\n"
                                                   "• La balle doit être immobile au début\n\n"
                                                   "• La vidéo doit être filmée perpendiculairement au mouvement de la balle\n\n"),
                                             **INSTRUCTIONS_STYLE)
        self.instructions_msg.pack(padx = (15,15), pady=(10,0), fill = "x")

        self.instructions_frame.grid(row=3,column =1, columnspan = 2,pady =12, sticky = "ew")


        self.analysis_msg = ctk.CTkLabel(self, bg_color = BEIGE, text_color = DARK_GREEN, font = ANALYSIS_MSG_FONT) 


        self.speed_frame = ctk.CTkFrame(self, corner_radius = 15, fg_color = WHITE, bg_color = BEIGE)
        self.speed_title = ctk.CTkLabel(self.speed_frame, text = "Vitesse initiale",
                                        text_color = DARK_GREEN, font = ("Arial", 15, "bold"))
        self.speed_title.pack(padx=20,pady=(15,15))
        self.speed_result = ctk.CTkLabel(self.speed_frame,
                                        text = "",
                                        text_color = DARK_GREEN,
                                        font = ("Arial", 35, "bold"))
        self.speed_result.pack(padx=20, pady=0)
        self.speed_unit = ctk.CTkLabel(self.speed_frame,
                                       text = "km/h", text_color = DARK_GREEN, font = ("Arial", 15, "bold"))
        self.speed_unit.pack(padx=20, pady = (15,15))
        


        self.distance_frame = ctk.CTkFrame(self, corner_radius = 15, fg_color = WHITE, bg_color = BEIGE)
        self.distance_title = ctk.CTkLabel(self.distance_frame,
                                        text = "Distance horizontale",
                                        text_color = DARK_GREEN,
                                        font = ("Arial", 15, "bold"))
        self.distance_title.pack(padx=20,pady=(15,15))
        self.distance_result = ctk.CTkLabel(self.distance_frame,
                                        text = "",
                                        text_color = DARK_GREEN,
                                        font = ("Arial", 35, "bold"))
        self.distance_result.pack(padx=20, pady=0)
        self.distance_unit = ctk.CTkLabel(self.distance_frame,
                                       text = "verges", text_color = DARK_GREEN, font = ("Arial", 15, "bold"))
        self.distance_unit.pack(padx=20, pady = (15,15))



        self.maxHeight_frame = ctk.CTkFrame(self, corner_radius = 15, fg_color = WHITE, bg_color = BEIGE)
        self.maxHeight_title = ctk.CTkLabel(self.maxHeight_frame,
                                        text = "Hauteur maximale",
                                        text_color = DARK_GREEN,
                                        font = ("Arial", 15, "bold"))
        self.maxHeight_title.pack(padx=20,pady=(15,15))
        self.maxHeight_result = ctk.CTkLabel(self.maxHeight_frame,
                                        text = "",
                                        text_color = DARK_GREEN,
                                        font = ("Arial", 35, "bold"))
        self.maxHeight_result.pack(padx=20, pady=0)
        self.maxHeight_unit = ctk.CTkLabel(self.maxHeight_frame,
                                       text = "Mètres", text_color = DARK_GREEN, font = ("Arial", 15, "bold"))
        self.maxHeight_unit.pack(padx=20, pady = (15,15))



        self.launchAngle_frame = ctk.CTkFrame(self, corner_radius = 15, fg_color = WHITE, bg_color = BEIGE)
        self.launchAngle_title = ctk.CTkLabel(self.launchAngle_frame,
                                        text = "Angle de lancement",
                                        text_color = DARK_GREEN,
                                        font = ("Arial", 15, "bold"))
        self.launchAngle_title.pack(padx=20,pady=(15,15))
        self.launchAngle_result = ctk.CTkLabel(self.launchAngle_frame,
                                        text = "",
                                        text_color = DARK_GREEN,
                                        font = ("Arial", 35, "bold"))
        self.launchAngle_result.pack(padx=20, pady=0)
        self.launchAngle_unit = ctk.CTkLabel(self.launchAngle_frame,
                                       text = "Degrés", text_color = DARK_GREEN, font = ("Arial", 15, "bold"))
        self.launchAngle_unit.pack(padx=20, pady = (15,15))



        self.graph_frame = ctk.CTkFrame(self, 
                                        corner_radius = 15, 
                                        fg_color = WHITE, 
                                        bg_color = BEIGE)


        self.reset_button = ctk.CTkButton(
            self,
            text = "Analyser une autre vidéo",
            command = self.restart,
            **BUTTON_STYLE
            )

    def choose_video(self):
        path = select_video()
        if not path:
            return

        self.video_button.grid_remove()
        self.instructions_frame.grid_remove()

        self.analysis_msg.grid(row=2,column =0, columnspan = 4, pady =20)
        self.analysis_msg.configure(text="Analyse en cours...")

        Thread(target=self._analyse, args=(path,),daemon=True).start()
        self.after(50,self._verify_result)


    def _analyse(self,path):
        try:
            resultat = self.analyse_video(path)
        except Exception as error:
            self.resultats.put(("erreur", str(error)))
        else:
            self.resultats.put(("success", resultat))


    def _verify_result(self):
        try: 
            state, value = self. resultats.get_nowait()
        except Empty:
            self.after(50, self._verify_result)
            return

        if state == "erreur":
            self.analysis_msg.configure(text=f"Erreur: {value}")
            self.reset_button.grid(row=4, column = 1,columnspan=2,pady =20)
            return

        speed,distance, trajectory, launch_angle = value

        max_height = np.max(trajectory[:,2])/1000

        self.analysis_msg.configure(text="")
        
        self.speed_result.configure(text = f"{speed:.2f}")
        self.speed_frame.grid(row = 2, column = 0, columnspan=1, pady = 10, padx = 8, sticky = "ew")

        self.distance_result.configure(text = f"{distance:.2f}")
        self.distance_frame.grid(row = 2, column = 1, columnspan=1, pady = 10, padx = 8, sticky = "ew")

        self.maxHeight_result.configure(text = f"{max_height:.2f}")
        self.maxHeight_frame.grid(row = 2, column =2, columnspan = 1, pady = 10, padx = 8, sticky = "ew")


        self.launchAngle_result.configure(text = f"{launch_angle:.2f}")
        self.launchAngle_frame.grid(row = 2, column =3, columnspan = 1, pady = 10, padx = 8, sticky = "ew")
        
        self.trajectory, self.animation = plot(trajectory, self.graph_frame)
        self.graph_frame.grid(row =3, column =0,
                              columnspan = 4,
                              padx = 10, pady = 20,
                              sticky="ew")

        self.reset_button.grid(row=4, column = 1,columnspan=2,pady =20)

   
    def restart(self):
        if self.animation is not None:
            if self.animation.event_source is not None:
                self.animation.event_source.stop()
            self.animation = None

        if self.trajectory is not None:
            self.trajectory.get_tk_widget().destroy()
            self.trajectory = None

        self.speed_frame.grid_remove()
        self.distance_frame.grid_remove()
        self.maxHeight_frame.grid_remove()
        self.launchAngle_frame.grid_remove()

        self.graph_frame.grid_remove()

        self.analysis_msg.configure(text="")

        self.reset_button.grid_remove()
        self.video_button.grid()
        self.instructions_frame.grid()
