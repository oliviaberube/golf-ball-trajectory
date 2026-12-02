import tkinter as tk
import numpy as np
from tkinter import filedialog, ttk
from queue import Empty, SimpleQueue
from threading import Thread
from matplotlib import animation
from matplotlib.pyplot import Figure
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg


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


    figure = Figure(figsize=(7.5,3.5),dpi=100,facecolor="#f5f0e6")
    ax = figure.add_subplot(1, 1, 1, aspect = 'auto' )


    ax.plot(x_m, y_m, c = "#1e3b2f")
    ax.set_title("Trajectoire de la balle", fontsize=20, verticalalignment='bottom', c = '#1e3b2f')
    ax.set_xlabel("Distance horizontale (m)")
    ax.set_ylabel("Hauteur (m)")
    ax.grid(alpha = 0.3)
    ax.set_facecolor("#f5f0e6")
    

    ball, = ax.plot([x_anim[0]], [y_anim[0]], c = "#C8B48A" , marker ='o')

    def animate_func(i):
        ball.set_data([x_anim[i]], [y_anim[i]])

    figure.tight_layout()
    canvas = FigureCanvasTkAgg(figure,master = parent)

    anim = animation.FuncAnimation(figure ,animate_func, frames= len(times) , interval = 50)

    canvas.draw()
    graph = canvas.get_tk_widget()
    graph.configure(background = "#f5f0e6")
    graph.grid(row= 3, column = 0, columnspan = 3, pady = (10,20))

    return canvas, anim

    

class MainWindow(ttk.Frame):


    def __init__(self, root, analyse_video):
        super().__init__(root, padding = 20)
        self.analyse_video = analyse_video
        self.resultats = SimpleQueue()

        beige = "#f5f0e6"
        brown = "#C8B48A"
        dark_green = "#1e3b2f"


        style = ttk.Style(self)
        style.theme_use("clam")
        style.configure("golf.TFrame", background = beige)
        self.configure(style="golf.TFrame")

        style.configure("title.TLabel", background=beige, foreground=dark_green, font=("TkDefaultFont", 30, "bold"), anchor="center")
        ttk.Label(master=self, text="Analyse de la trajectoire et de la vitesse d'une balle de golf", style="title.TLabel").grid(
            row=0,
            column=1,
            columnspan=2,
            pady = (0,40))
       

        style.configure("button.TButton", background=beige, foreground=dark_green, relief=tk.GROOVE, font=("TkDefaultFont", 20, "bold"))
        style.map("button.TButton", background=[("active", brown)], foreground=[("active", "#000")])

        self.video_button = ttk.Button(
            self,
            text = "Sélectionnez une vidéo",
            command = self.choose_video,
            style = "button.TButton"
            )
        self.video_button.grid(row=3, column = 1,columnspan=2,pady =20)

        style.configure("videoInstructions.TLabel", background=beige, foreground=dark_green, font=("TkDefaultFont", 12, "bold"), anchor="center")
        self.instructions_msg = ttk.Label(master=self,text="La vidéo sélectionnée doit être d'au moins 120 fps, résolution minimale de 720p", style = "videoInstructions.TLabel")
        self.instructions_msg.grid(row=4,column =1, columnspan = 2,pady =12)
  

        style.configure("Analysis_msg.TLabel", background = beige, foreground = dark_green, font=("TkDefaultFont", 20, "bold")) 
        self.message = ttk.Label(self, style="Analysis_msg.TLabel")
        self.message.grid(row=2,column =0, columnspan = 2, sticky = "w", pady =20)

        self.speed_result = ttk.Label(self, style = "Analysis_msg.TLabel")
        self.speed_result.grid(row = 2, column = 0, columnspan=2, sticky="w", pady = (4,0))

        self.distance_result = ttk.Label(self, style = "Analysis_msg.TLabel")
        self.distance_result.grid(row = 2, column = 2, columnspan=2, sticky="w", pady = (4,0))


        self.reset_button = ttk.Button(
            self,
            text = "Analyser une autre vidéo",
            command = self.restart,
            style = "button.TButton"
            )

    def choose_video(self):
        path = select_video()
        if not path:
            return

        self.video_button.grid_remove()
        self.instructions_msg.grid_remove()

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
        self.speed_result.configure(text = f"Vitesse initiale  : {speed:.2f} km/h")
        self.distance_result.configure(text= f"Distance horizontale: {distance:.2f} verges")
        

        self.trajectory, self.animation = plot(trajectory, self)

        self.reset_button.grid(row=4, column = 1,columnspan=2,pady =20)


        
    def restart(self):
        if self.animation.event_source is not None:
            self.animation.event_source.stop()
        self.trajectory.get_tk_widget().destroy()

        self.speed_result.configure(text="")
        self.distance_result.configure(text="")
        self.message.configure(text="")

        self.reset_button.grid_remove()
        self.video_button.grid()
        self.instructions_msg.grid()
