"""Minimal local desktop UI; one campaign at a time, reports outside target."""
from pathlib import Path
import subprocess,sys,threading,queue,json,tkinter as tk
from tkinter import ttk,filedialog,messagebox
ROOT=Path(__file__).resolve().parent
root=tk.Tk();root.title('LevelUpDiag — KeyFlow');root.minsize(740,460)
body=ttk.Frame(root,padding=20);body.pack(fill='both',expand=True)
ttk.Label(body,text='KeyFlow diagnostics',font=('Segoe UI',18,'bold')).pack(anchor='w')
ttk.Label(body,text='Validation locale · aucun déploiement ni installation de dépendances').pack(anchor='w',pady=(0,16))
target=tk.StringVar(value='C:/mycode/UCKK/KeyFlow(formulaires)')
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
