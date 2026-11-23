import tkinter as tk
from tkinter import filedialog, ttk
from queue import Empty, SimpleQueue
from threading import Thread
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
    style = ttk.Style()

    _,x, y = trajectory.T 

    figure = Figure(figsize=(8,5),dpi=100,facecolor="none")
    ax = figure.add_subplot(1, 1, 1, aspect = 1 )


    ax.plot(x, -y)

    ax.set_title("Trajectoire de la balle", fontsize=20, verticalalignment='bottom')
    ax.set_xlabel("Distance horizontale (mm)")
    ax.set_ylabel("Hauteur (mm)")
    ax.grid(alpha = 0.3)

    canvas = FigureCanvasTkAgg(figure,master = parent)
    canvas.draw()
    graph = canvas.get_tk_widget()
    graph.configure(background = "#f5f0e6")
    graph.grid(row= 3, column = 0, columnspan = 3)

    return canvas

    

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
            columnspan=2)
       

        style.configure("button.TButton", background=beige, foreground=dark_green, relief=tk.GROOVE, font=("TkDefaultFont", 20, "bold"))
        style.map("button.TButton", background=[("active", brown)], foreground=[("active", "#000")])

        self.video_button = ttk.Button(
            self,
            text = "Sélectionnez une vidéo",
            command = self.choose_video,
            style = "button.TButton"
            )
        self.video_button.grid(row=2, column = 0,columnspan=2, pady = 12)

        style.configure("Analysis_msg.TLabel", background = beige, foreground = dark_green, font=("TkDefaultFont", 12, "bold")) 
        self.message = ttk.Label(self, style="Analysis_msg.TLabel", wraplength = 750)
        self.message.grid(row=2,column =0, columnspan = 2, sticky = "w")

    def choose_video(self):
        path = select_video()
        if not path:
            return

        self.video_button.grid_remove()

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
        self.message.configure(
            text = f"Vitesse initiale  : {speed:.2f} km/h\n"
            f"Distance horizontale: {distance:.2f} verges"
        )
        plot(trajectory,self)