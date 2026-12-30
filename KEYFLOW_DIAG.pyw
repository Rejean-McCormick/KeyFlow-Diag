"""Minimal local desktop UI; one campaign at a time, reports outside target."""
from pathlib import Path
import subprocess,sys,threading,queue,json,tkinter as tk
from tkinter import ttk,filedialog,messagebox
ROOT=Path(__file__).resolve().parent


def _wormhole_button(parent):
    """Open the ecosystem navigator without sending diagnostic data."""
    import webbrowser
    from tkinter import PhotoImage, TclError

    def open_wormhole():
        url = "http://127.0.0.1:47653/"
        try:
            if webbrowser.open_new_tab(url):
                return
        except (OSError, webbrowser.Error):
            pass
        messagebox.showerror("Wormhole", f"Aucun navigateur ne s’est ouvert. Ouvrez cette adresse manuellement.\n{url}", parent=parent)

    button = ttk.Button(
        parent, text="Ouvrir Wormhole", command=open_wormhole,
        takefocus=True, cursor="hand2", padding=(6, 3),
    )
    # Embedded UCKK symbol keeps the launcher independent of the working directory.
    symbol = (
        "iVBORw0KGgoAAAANSUhEUgAAAC4AAAAUCAYAAADyWA/8AAACzElEQVR42s2Vz29UVRTHP+f2DVjeKB"
        "0C2GjKtKhhgfwHEDYQ48YFhEQ3NISZYdoGEkBDAsGEGNKFhQKhM51OgSUrt7pz2YVxJRsSjSLFVI2G"
        "TtB5tDPvfllMUeOP0Jl5JZ7kJu/lvu/7fu55552DJFa7Bo7li9li/mA7mmetVwqFzdli7mK7OkcbIa"
        "c5UHl7Pv8yCUXQ4y9JpNrVtQU+X6p+Jfg0DjSTBPTAaGEvcDBlwcSaggN4gnNg+7KjuUPdQL9x4sR6"
        "J00LK39TLv+85uDz5fIPmF1FVnp9ZGRrp+CNRnQe2BY0NNGJ3nUi6l2Kx4G4SfNKJ/rto0d3CN6XWe"
        "nbavWn5wZ+98aNR8guCt4bLOYPtKO1CxdcjM0C3sV2udMv5joVbpFNg76WMTWQy21arW7bj/N5ZLsF"
        "pXuVysJzB/+yUmkgOwv0u9TqMjc0dqQfbByoB00+7ubndt2I71dmPwHmgOHB0cLbz5wDvmcSyHRT24"
        "mAS5JHJ1cuq0Mnj/T9Z4mMFN4S9i7w2zr1dJXtrsFb7XH2C8Ft4FW/FIz/66A5darX0BSAYLKTvp04"
        "OIBvcgaoI45li/n9/zCJHn0IvIZYNEtNJuGZCPiDavWBwRXAMM1sHRtL/1kiuTeB0wAyJr4vlR7+b8"
        "AB6m7dOLAANtgbL3/0tGcbNg2kgF82LPtrSfmZpKTeRXakkAfNAN6c7ZH3u2iBY9IH96ZnJ5LySizj"
        "APd/XbwJ3AGcPJ+BXV/ZWog3vDSVpFfXGe8/fDhMh2HYsOU0uAziODD8t8c+l/wZC3oifBzB+ocuiq"
        "Lvbt163DH40NjRrG/aTjmFYBlJoTMXyvs05vqQQhmhwYvARiAt/rjvA6ybUQAsAnUgAmqt7mQRRg1U"
        "x4jwqpnZ7xiPBTVJc0HcZBjjHdTyNwxJYLa0IvwrWQ2oGWscJgdkgAwCzNDTY7YYX3gCgF2RFDNsRC"
        "4AAAAASUVORK5CYII="
    )
    try:
        button.wormhole_logo = PhotoImage(master=button, data=symbol)
    except TclError:
        button.configure(text="kOA · Ouvrir Wormhole")
    else:
        button.configure(image=button.wormhole_logo, compound="left")

    def on_return(_event):
        button.invoke()
        return "break"

    button.bind("<Return>", on_return)
    return button


root=tk.Tk();root.title('LevelUpDiag — KeyFlow');root.minsize(740,460)
body=ttk.Frame(root,padding=20);body.pack(fill='both',expand=True)
wormhole_bar = ttk.Frame(body)
wormhole_bar.pack(fill="x")
_wormhole_button(wormhole_bar).pack(side="left", padx=(0, 10))
ttk.Label(wormhole_bar,text='KeyFlow diagnostics',font=('Segoe UI',18,'bold')).pack(side="left")
ttk.Label(body,text='Validation locale · aucun déploiement ni installation de dépendances').pack(anchor='w',pady=(0,16))
target=tk.StringVar(value='C:/mycode/KeyFlow/KeyFlow')
row=ttk.Frame(body);row.pack(fill='x');ttk.Entry(row,textvariable=target).pack(side='left',fill='x',expand=True)
def browse():
    folder=filedialog.askdirectory()
    if folder:target.set(folder)
ttk.Button(row,text='Choisir le dépôt',command=browse).pack(side='left',padx=6)
campaign=tk.StringVar(value='standard')
row=ttk.Frame(body);row.pack(fill='x',pady=12)
ttk.Radiobutton(row,text='Inventaire / documents',variable=campaign,value='baseline').pack(side='left')
ttk.Radiobutton(row,text='Validation locale',variable=campaign,value='standard').pack(side='left',padx=10)
log=tk.Text(body,wrap='word',height=12,state='disabled');log.pack(fill='both',expand=True)
q=queue.Queue();running=False
def append(s):
    log.configure(state='normal');log.insert('end',s);log.see('end');log.configure(state='disabled')
def run():
    global running
    if running:return
    path=Path(target.get())
    if not path.is_dir():messagebox.showerror('Dépôt','Choisir un dossier KeyFlow valide.');return
    selected=campaign.get();running=True;start.configure(state='disabled');append('\nCampagne '+selected+'…\n')
    def worker():
        try:
            p=subprocess.Popen([sys.executable,str(ROOT/'levelupdiag.py'),'--target',str(path),'run',selected],stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True,encoding='utf-8',errors='replace',cwd=ROOT)
            for line in p.stdout:q.put(('text',line))
            q.put(('done',p.wait()))
        except OSError as e:q.put(('text',str(e)+'\n'));q.put(('done',30))
    threading.Thread(target=worker,daemon=True).start()
def poll():
    global running
    try:
        while True:
            kind,value=q.get_nowait()
            if kind=='text':append(value)
            else:append(f'Code de sortie : {value}\n');start.configure(state='normal');running=False
    except queue.Empty:pass
    root.after(100,poll)
def on_close():
    if running:
        messagebox.showinfo('Diagnostic en cours','Attendez la fin de la campagne avant de fermer.')
    else:root.destroy()
start=ttk.Button(row,text='VALIDER KEYFLOW',command=run);start.pack(side='right')
def reports():
    path=ROOT/'.levelupdiag'
    if not path.exists():messagebox.showinfo('Rapports','Aucun rapport écrit pour le moment.');return
    import os
    if sys.platform=='win32':os.startfile(path)
    else:messagebox.showinfo('Rapports',str(path))
ttk.Button(body,text='Rapports locaux',command=reports).pack(anchor='e',pady=8)
root.protocol('WM_DELETE_WINDOW',on_close);poll();root.mainloop()
