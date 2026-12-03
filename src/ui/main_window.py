from re import S
import tkinter as tk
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
BUTTON_FONT = (FONT_FAMILY, 20, "bold")
INSTRCUTIONS_FONT = (FONT_FAMILY, 15)
INSTRUCTIONS_TITLE_FONT = (FONT_FAMILY, 20, "bold")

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
    "bg_color" : BEIGE,
    "fg_color" : DARK_GREEN,
    "text_color" : WHITE,
    "font" : TITLE_FONT,
    "width" : 300,
    "height" : 100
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


    figure = Figure(figsize=(7.5,3.5),dpi=100,facecolor= WHITE)
    ax = figure.add_subplot(1, 1, 1, aspect = 'auto' )


    ax.plot(x_m, y_m, c = DARK_GREEN)
    ax.set_title("Trajectoire de la balle", 
                 fontfamily = FONT_FAMILY, fontsize=20, 
                 verticalalignment='bottom', c = DARK_GREEN)
    ax.set_xlabel("Distance horizontale (m)")
    ax.set_ylabel("Hauteur (m)")
    ax.grid(alpha = 0.3)
    ax.set_facecolor(WHITE)
    

    ball, = ax.plot([x_anim[0]], [y_anim[0]], c = BROWN , marker ='o')

    def animate_func(i):
        ball.set_data([x_anim[i]], [y_anim[i]])

    figure.tight_layout()
    canvas = FigureCanvasTkAgg(figure,master = parent)

    anim = animation.FuncAnimation(figure ,animate_func, frames= len(times) , interval = 50)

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

        style = ttk.Style(self)
        style.theme_use("clam")
        style.configure("golf.TFrame", background = BEIGE)
        self.configure(style="golf.TFrame")

        style.configure("title.TLabel", background = BEIGE, foreground = DARK_GREEN, font = TITLE_FONT, anchor="center")
        ctk.CTkLabel(master=self, text="Analyse d'une balle de golf", **TITLE_STYLE).grid(
            row=0,
            column=0,
            columnspan=4,
            pady = (0,30),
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


  
        style.configure("Analysis_msg.TLabel", background = BEIGE, foreground = DARK_GREEN, font=("TkDefaultFont", 20, "bold")) 
        self.message = ttk.Label(self, style="Analysis_msg.TLabel")
        self.message.grid(row=2,column =0, columnspan = 2, sticky = "w", pady =20)


        self.speed_frame = ctk.CTkFrame(self, corner_radius = 15, fg_color = WHITE, bg_color = BEIGE)
        self.speed_title = ctk.CTkLabel(self.speed_frame,
                                        text = "Vitesse initiale",
                                        text_color = DARK_GREEN,
                                        font = ("Arial", 15, "bold"))
        self.speed_title.pack(padx=20,pady=(15,0))
        self.speed_result = ctk.CTkLabel(self.speed_frame,
                                        text = "",
                                        text_color = DARK_GREEN,
                                        font = ("Arial", 30, "bold"))
        self.speed_result.pack(padx=20, pady=(0,15))
        

        self.distance_frame = ctk.CTkFrame(self, corner_radius = 15, fg_color = WHITE, bg_color = BEIGE)
        self.distance_title = ctk.CTkLabel(self.distance_frame,
                                        text = "Distance horizontale",
                                        text_color = DARK_GREEN,
                                        font = ("Arial", 15, "bold"))
        self.distance_title.pack(padx=20,pady=(15,0))
        self.distance_result = ctk.CTkLabel(self.distance_frame,
                                        text = "",
                                        text_color = DARK_GREEN,
                                        font = ("Arial", 30, "bold"))
        self.distance_result.pack(padx=20, pady=(0,15))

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

        self.message.configure(text="Analyse en cours...")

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
            self.message.configure(text=f"Erreur: {value}")
            self.video_button.grid()
            return

        speed,distance, trajectory = value

        self.message.configure(text="")
        
        self.speed_result.configure(text = f"{speed:.2f} km/h")
        self.speed_frame.grid(row = 2, column = 0, columnspan=2, pady = 10, padx = 10, sticky = "ew")

        self.distance_result.configure(text = f"{distance:.2f} verges")
        self.distance_frame.grid(row = 2, column = 2, columnspan=2, pady = 10, padx = 10, sticky = "ew")
        
        self.trajectory, self.animation = plot(trajectory, self.graph_frame)
        self.graph_frame.grid(row =3, column =0,
                              columnspan = 4,
                              padx = 10, pady = 20,
                              sticky="ew")

        self.reset_button.grid(row=4, column = 1,columnspan=2,pady =20)

   
    def restart(self):
        if self.animation.event_source is not None:
            self.animation.event_source.stop()
        self.trajectory.get_tk_widget().destroy()

        self.speed_frame.grid_remove()
        self.distance_frame.grid_remove()
        self.graph_frame.grid_remove()

        self.message.configure(text="")

        self.reset_button.grid_remove()
        self.video_button.grid()
        self.instructions_frame.grid()
