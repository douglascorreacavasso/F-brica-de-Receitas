"""Aplicativo desktop nativo Tk. Nenhum servidor HTTP ou navegador é iniciado."""
# Janela do Windows • infraestrutura Codex, 27/12/2026
"""Moldura Windows para a janela principal. Mantém cliente, eventos e menu do sistema."""
def janela_desktop(app):
    import sys
    if sys.platform != "win32":
        return app
    if hasattr(app, "winfo_id"):
        def attach():
            import ctypes as c
            root = c.windll.user32.GetAncestor(app.winfo_id(), 2)
            if root:
                _moldura_windows(root, app)
        app.bind("<Map>", lambda e: attach() if e.widget is app else None, add="+")
        app.after(60, attach)
    elif hasattr(app.events, "before_show"):
        def attach():
            if hasattr(app.native, "Handle"):
                _moldura_windows(int(app.native.Handle.ToInt64()), app)
        app.events.before_show += attach
    return app


def _moldura_windows(hwnd, owner):
    import ctypes as c
    from ctypes import wintypes as w
    import logging
    if getattr(owner, "_desktop_frame_hwnd", None) == hwnd:
        return
    u, g, cc = (c.WinDLL(x) for x in ("user32", "gdi32", "comctl32"))
    ptr, num, uint, rect = c.c_void_p, c.c_ssize_t, c.c_size_t, w.RECT
    callback = c.WINFUNCTYPE(num, ptr, w.UINT, uint, num, uint, uint)
    def api(lib, name, out, *types):
        fn = getattr(lib, name)
        fn.restype, fn.argtypes = out, types
        return fn
    forward = api(cc, "DefSubclassProc", num, ptr, w.UINT, uint, num)
    install = api(cc, "SetWindowSubclass", w.BOOL, ptr, callback, uint, uint)
    remove = api(cc, "RemoveWindowSubclass", w.BOOL, ptr, callback, uint)
    region = api(u, "SetWindowRgn", c.c_int, ptr, ptr, w.BOOL)
    rounded = api(g, "CreateRoundRectRgn", ptr, *([c.c_int] * 6))
    box = api(g, "CreateRectRgn", ptr, *([c.c_int] * 4))
    union = api(g, "CombineRgn", c.c_int, ptr, ptr, ptr, c.c_int)
    delete = api(g, "DeleteObject", w.BOOL, ptr)
    zoom = api(u, "IsZoomed", w.BOOL, ptr)
    iconic = api(u, "IsIconic", w.BOOL, ptr)
    bounds = api(u, "GetWindowRect", w.BOOL, ptr, c.POINTER(rect))
    dc_for = api(u, "GetWindowDC", ptr, ptr)
    release = api(u, "ReleaseDC", c.c_int, ptr, ptr)
    paint = api(u, "FillRect", c.c_int, ptr, c.POINTER(rect), ptr)
    brush = api(g, "CreateSolidBrush", ptr, w.DWORD)
    font = api(g, "GetStockObject", ptr, c.c_int)
    select = api(g, "SelectObject", ptr, ptr, ptr)
    text = api(u, "DrawTextW", c.c_int, ptr, w.LPCWSTR, c.c_int, c.POINTER(rect), w.UINT)
    color = api(g, "SetTextColor", w.DWORD, ptr, w.DWORD)
    mode = api(g, "SetBkMode", c.c_int, ptr, c.c_int)
    title = api(u, "GetWindowTextW", c.c_int, ptr, w.LPWSTR, c.c_int)
    post = api(u, "PostMessageW", w.BOOL, ptr, w.UINT, uint, num)
    style = api(u, "GetWindowLongW", w.LONG, ptr, c.c_int)
    position = api(u, "SetWindowPos", w.BOOL, ptr, ptr, *([c.c_int] * 5))
    dpi = api(u, "GetDpiForWindow", w.UINT, ptr) if hasattr(u, "GetDpiForWindow") else lambda h: 96
    adjust = api(u, "AdjustWindowRectExForDpi", w.BOOL, c.POINTER(rect), w.DWORD, w.BOOL, w.DWORD, w.UINT) if hasattr(u, "AdjustWindowRectExForDpi") else None
    classic = api(u, "AdjustWindowRectEx", w.BOOL, c.POINTER(rect), w.DWORD, w.BOOL, w.DWORD)
    last = None

    def frame(h, msg, wp, lp, ident, data):
        nonlocal last
        try:
            if msg == 0x82:  # WM_NCDESTROY
                remove(h, proc, ident)
            elif msg in (0x83, 5, 0x85, 0x86, 0x84, 0xa1, 0xae, 0xaf):
                flags = style(h, -16)
                if flags & 0xc00000 != 0xc00000 or iconic(h) or u.GetMenu(w.HWND(h)):
                    return forward(h, msg, wp, lp)
                scale = (dpi(h) or 96) / 96
                full = bool(zoom(h))
                edge = round((8 if full else 3) * scale)
                bar, button, radius = round(27*scale), round(42*scale), round(14*scale)
                # Preserve native client margins. WinForms uses these to recover RestoreBounds.
                if not full:
                    margins = rect()
                    args = (c.byref(margins), flags, False, style(h, -20))
                    valid = adjust(*args, dpi(h) or 96) if adjust else classic(*args)
                    if valid and margins.right > 0 and -margins.top > margins.right:
                        edge = margins.right
                        bar = -margins.top - edge
                if msg == 0x83 and lp:  # WM_NCCALCSIZE
                    r = c.cast(lp, c.POINTER(rect)).contents
                    r.left += edge
                    r.right -= edge
                    r.top += edge + bar
                    r.bottom -= edge
                    return 0
                r = rect()
                bounds(h, c.byref(r))
                width, height = r.right-r.left, r.bottom-r.top
                if msg == 5 and width > 60 and height > 60:
                    key = (width, height, full, radius)
                    if last != key:
                        last = key
                        if full:
                            region(h, None, True)
                        else:
                            top = rounded(0, 0, width+1, height+1, radius*2, radius*2)
                            bottom = box(0, radius, width, height)
                            if top and bottom and union(top, top, bottom, 2) and region(h, top, True):
                                top = None  # Windows owns the region after success.
                            if top:
                                delete(top)
                            if bottom:
                                delete(bottom)
                elif msg in (0x85, 0x86, 0xae, 0xaf):
                    dc = dc_for(h)
                    if dc:
                        bg = brush(0x261a10)
                        old = select(dc, font(17))
                        try:
                            for band in ((0,0,width,edge+bar),(0,edge+bar,edge,height),
                                         (width-edge,edge+bar,width,height),(edge,height-edge,width-edge,height)):
                                paint(dc, c.byref(rect(*band)), bg)
                            mode(dc, 1)
                            color(dc, 0xefe5da)
                            caption = c.create_unicode_buffer(300)
                            title(h, caption, len(caption))
                            right = width-edge
                            text(dc, caption.value, -1, c.byref(rect(radius,edge,right-3*button,edge+bar)), 0x8824)
                            for i, label in enumerate(("×", "❐" if full else "□", "–")):
                                x = right-(i+1)*button
                                text(dc, label, -1, c.byref(rect(x,edge,x+button,edge+bar)), 0x25)
                        finally:
                            select(dc, old)
                            delete(bg)
                            release(h, dc)
                    return 1 if msg == 0x86 else 0
                elif msg == 0x84:  # WM_NCHITTEST
                    x, y = c.c_short(lp).value-r.left, c.c_short(lp >> 16).value-r.top
                    if not full and flags & 0x40000:
                        side = -1 if x < edge else 1 if x >= width-edge else 0
                        if y < edge:
                            return 13 if side < 0 else 14 if side > 0 else 12
                        if y >= height-edge:
                            return 16 if side < 0 else 17 if side > 0 else 15
                        if side:
                            return 10 if side < 0 else 11
                    if y < edge + bar:
                        slot = (width-edge-1-x) // button
                        if slot == 0:
                            return 20
                        if slot == 1 and flags & 0x10000:
                            return 9
                        if slot == 2 and flags & 0x20000:
                            return 8
                        return 2
                    return 1
                elif msg == 0xa1 and wp in (8,9,20):
                    post(h, 0x112, {8:0xf020, 9:0xf120 if full else 0xf030, 20:0xf060}[wp], 0)
                    return 0
        except Exception:
            logging.exception("Falha na moldura da janela")
        return forward(h, msg, wp, lp)

    proc = callback(frame)
    if install(hwnd, proc, 311, 0):
        owner._desktop_frame_ref = proc
        owner._desktop_frame_hwnd = hwnd
        position(hwnd, None, 0, 0, 0, 0, 0x37)



import argparse,ctypes,json,queue,sys,threading,traceback
from pathlib import Path
import tkinter as tk
from tkinter import ttk,filedialog,messagebox
from desktop_core import ROOT,MODOS,AULAS,cenario,processar,verificar,resumo,catalogo
from tooltips import attach,button_help
BG='#15131d'; SIDE='#1b1825'; CARD='#211e2d'; INSET='#15131d'; TEXT='#f4f0fa'; MUTED='#bdb5cc'; GOLD='#e5c27d'; PURPLE='#ac91e5'; GREEN='#94d6b2'; RED='#ffafad'; LINE='#40364f'
VERSION='35.0.0'

def window_limits(root):
    # Leave room for title bar, taskbar and Dock; Tk reports logical pixels.
    width=max(320,root.winfo_screenwidth()-32)
    height=max(240,root.winfo_screenheight()-96)
    return width,height

def fitted_size(root,width,height):
    available_w,available_h=window_limits(root)
    return min(width,available_w),min(height,available_h)

def setup_identity():
    if sys.platform=='win32':
        try:ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID('DouglasCavasso.FabricaReceitas.Desktop')
        except Exception:pass

def dump(x):return json.dumps(x,ensure_ascii=False,indent=2,allow_nan=False)

class App:
    def __init__(self,root):
        self.root=root;self.page=None;self.workspace=None;self.return_page='oficina';self.mode='sintetizar';self.step=0;self.variant=0;self.answer=tk.IntVar(value=-1);self.result=None;self.result_mode=None;self.progress={};self.history=[];self.busy=False;self.q=queue.Queue();self.generation=0
        root.title('Fábrica de Receitas • V35')
        w,h=fitted_size(root,1360,820);minimum=fitted_size(root,900,650)
        root.minsize(*minimum);root.geometry(f'{w}x{h}');root.configure(bg=BG)
        try:
            self.icon=tk.PhotoImage(file=str(ROOT/'icone.png'));root.iconphoto(True,self.icon)
            if sys.platform=='win32':root.iconbitmap(str(ROOT/'icone.ico'))
        except tk.TclError:pass
        sty=ttk.Style();sty.theme_use('clam');sty.configure('TCombobox',fieldbackground=INSET,background=CARD,foreground=TEXT,arrowcolor=GOLD,padding=8);sty.map('TCombobox',fieldbackground=[('readonly',INSET)],foreground=[('readonly',TEXT)]);sty.configure('Vertical.TScrollbar',background=LINE,troughcolor=BG,arrowcolor=MUTED,bordercolor=BG,lightcolor=LINE,darkcolor=LINE)
        root.option_add('*Font','{Segoe UI} 10');root.option_add('*TCombobox*Listbox.background',INSET);root.option_add('*TCombobox*Listbox.foreground',TEXT)
        self.shell=tk.Frame(root,bg=BG);self.shell.pack(fill='both',expand=True)
        self.sidebar=tk.Frame(self.shell,bg=SIDE,width=202 if w>=900 else 170);self.sidebar.pack(side='left',fill='y');self.sidebar.pack_propagate(False)
        brand=tk.Frame(self.sidebar,bg=SIDE);brand.pack(fill='x',padx=19,pady=(25,20))
        if hasattr(self,'icon'):
            self.small_icon=self.icon.subsample(4,4);tk.Label(brand,image=self.small_icon,bg=SIDE).pack(anchor='w')
        self.label(brand,'FÁBRICA DE\nRECEITAS',19,GOLD,True,bg=SIDE).pack(anchor='w',pady=(9,4));self.label(brand,'Conhecimento procedural',10,MUTED,bg=SIDE).pack(anchor='w');self.label(self.sidebar,'ÁREA DE TRABALHO',9,MUTED,True,bg=SIDE).pack(anchor='w',padx=20,pady=(15,8))
        self.nav={}
        for key,name in [('oficina','Criar receita'),('catalogo','Catálogo local')]:
            self.nav[key]=self.btn(self.sidebar,name,lambda k=key:self.go(k),nav=True);self.nav[key].pack(fill='x',padx=12,pady=3)
        foot=tk.Frame(self.sidebar,bg=SIDE);foot.pack(side='bottom',fill='x',padx=20,pady=18);self.label(foot,'●  LOCAL / OFFLINE',10,GREEN,True,bg=SIDE).pack(anchor='w');self.label(foot,'V35 • Douglas Cavasso\nContato no manual',9,MUTED,bg=SIDE,wrap=165).pack(anchor='w',pady=(8,0))
        right=tk.Frame(self.shell,bg=BG);right.pack(side='left',fill='both',expand=True)
        top=tk.Frame(right,bg=SIDE,highlightbackground=LINE,highlightthickness=1);top.pack(fill='x',padx=18,pady=(16,10))
        self.heading=self.label(top,'',17,TEXT,True,bg=SIDE);self.heading.pack(side='left',padx=15,pady=12)
        self.header_actions=tk.Frame(top,bg=SIDE);self.header_actions.pack(side='right',anchor='e',padx=6,pady=4)
        self.lesson_button=self.btn(self.header_actions,'Modo aula',lambda:self.go('lab'));self.lesson_button.pack(side='right',padx=4,pady=4)
        self.guide_button=self.btn(self.header_actions,'Como funciona?',lambda:self.go('aula'));self.guide_button.pack(side='right',padx=4,pady=4)
        self.back_button=self.btn(self.header_actions,'Voltar ao programa',self.back_to_work,True)
        self.header=top;self.header_layout=None;self.header_button_layout=None
        top.bind('<Configure>',lambda e:self.reflow_header(),add='+')
        self.count=self.label(right,'',10,GOLD,True,bg=BG)
        self.canvas=tk.Canvas(right,bg=BG,highlightthickness=0);sb=ttk.Scrollbar(right,orient='vertical',command=self.canvas.yview);sb.pack(side='right',fill='y');self.canvas.pack(fill='both',expand=True);self.canvas.configure(yscrollcommand=sb.set);attach(sb,'Role verticalmente a área de trabalho.')
        self.body=tk.Frame(self.canvas,bg=BG);self.win=self.canvas.create_window((0,0),window=self.body,anchor='nw');self.body.bind('<Configure>',lambda e:self.canvas.configure(scrollregion=self.canvas.bbox('all')));self.canvas.bind('<Configure>',lambda e:self.canvas.itemconfigure(self.win,width=e.width));root.bind_all('<MouseWheel>',self.scroll);root.bind_all('<Button-4>',self.scroll);root.bind_all('<Button-5>',self.scroll)
        self.go('oficina');root.after(75,self.poll)
    def reflow_header(self):
        width=self.header.winfo_width()
        if width<=1:return
        buttons=[self.lesson_button,self.guide_button]
        if self.back_button.winfo_manager():buttons.append(self.back_button)
        button_width=sum(b.winfo_reqwidth()+8 for b in buttons)+12
        button_mode='vertical' if width<button_width else 'horizontal'
        stacked=width<self.heading.winfo_reqwidth()+30+button_width
        if self.header_layout!=stacked:
            self.header_layout=stacked
            self.heading.pack_forget();self.header_actions.pack_forget()
            self.heading.pack(side='top' if stacked else 'left',anchor='w',padx=15,pady=(8,4) if stacked else 12)
            self.header_actions.pack(side='top' if stacked else 'right',anchor='e',fill='x' if stacked else 'none',padx=6,pady=4)
        signature=(button_mode,len(buttons))
        if self.header_button_layout!=signature:
            self.header_button_layout=signature
            for b in buttons:b.pack_forget()
            for b in buttons:
                b.pack(side='top' if button_mode=='vertical' else 'right',anchor='e',fill='x' if button_mode=='vertical' else 'none',padx=4,pady=4)
    def scroll(self,e):
        if isinstance(e.widget,(tk.Text,tk.Listbox,ttk.Combobox)):return
        self.canvas.yview_scroll(-1 if getattr(e,'num',None)==4 or getattr(e,'delta',0)>0 else 1,'units')
    def label(self,p,t,size=12,fg=TEXT,bold=False,bg=CARD,wrap=0):return tk.Label(p,text=t,font=('Segoe UI',size,'bold' if bold else 'normal'),fg=fg,bg=bg,anchor='w',justify='left',wraplength=wrap)
    def btn(self,p,t,cmd,primary=False,nav=False):return button_help(tk.Button(p,text=t,command=cmd,bg=GOLD if primary else SIDE if nav else '#392d4c',fg=BG if primary else TEXT,activebackground=PURPLE,activeforeground=BG,relief='flat',bd=0,padx=13,pady=10,font=('Segoe UI',10,'bold'),cursor='hand2',anchor='w' if nav else 'center',highlightthickness=1,highlightbackground=LINE),t)
    def card(self,parent=None):
        f=tk.Frame(parent or self.body,bg=CARD,highlightbackground=LINE,highlightthickness=1);f.pack(fill='x',padx=26,pady=(0,14));inner=tk.Frame(f,bg=CARD);inner.pack(fill='both',expand=True,padx=20,pady=16);return inner
    def para(self,p,t,fg=MUTED,size=12,bold=False):
        l=self.label(p,t,size,fg,bold,wrap=740);l.pack(fill='x',anchor='w',pady=(3,7));p.bind('<Configure>',lambda e:l.configure(wraplength=max(80,e.width-14)),add='+');return l
    def title(self,p,t):return self.para(p,t,TEXT,17,True)
    def bar(self,p):f=tk.Frame(p,bg=CARD);f.pack(fill='x',pady=(9,0));return f
    def remember_workspace(self):
        # Preserve the actual editor and result, not the lesson's temporary data.
        if self.page!='oficina':return
        raw=self.input.get('1.0','end-1c')
        dirty=self.input.edit_modified()
        self.workspace={'mode':self.mode,'raw':raw,'result':None if dirty else self.result,
                        'result_mode':None if dirty else self.result_mode,
                        'output':'Dados alterados. Execute uma nova análise.' if dirty else self.output.cget('text'),
                        'status':'Pronto para analisar.' if dirty else self.status.cget('text'),
                        'status_fg':GOLD if dirty else self.status.cget('fg'),
                        'saved':self.save_btn.cget('state')=='disabled' and self.result is not None}
    def back_to_work(self):
        self.go(self.return_page)
    def go(self,page):
        if self.busy:messagebox.showinfo('Análise em andamento','Aguarde o resultado antes de mudar de tela.');return
        if self.page==page and page=='oficina':return
        if self.page=='oficina':self.remember_workspace()
        if page in ('aula','lab','lesson') and self.page in ('oficina','catalogo'):self.return_page=self.page
        self.page=page;self.generation+=1
        for w in self.body.winfo_children():w.destroy()
        educational=page in ('aula','lab','lesson')
        for k,b in self.nav.items():b.configure(bg='#45345e' if k==page else SIDE,fg=GOLD if k==page else TEXT)
        self.guide_button.configure(bg='#45345e' if page=='aula' else '#392d4c',fg=GOLD if page=='aula' else TEXT)
        self.lesson_button.configure(bg='#45345e' if page in ('lab','lesson') else '#392d4c',fg=GOLD if page in ('lab','lesson') else TEXT)
        if educational:
            if not self.back_button.winfo_manager():self.back_button.pack(side='right',padx=4,pady=8)
            if not self.count.winfo_manager():self.count.pack(fill='x',padx=26,before=self.canvas,pady=(0,8))
        else:self.back_button.pack_forget();self.count.pack_forget()
        self.heading.configure(text={'aula':'Como funciona','lab':'Modo aula','oficina':'Criar receita','catalogo':'Catálogo local','lesson':'Aula guiada'}[page]);self.count.configure(text=f'{sum(x["motor_aprovado"] for x in self.progress.values())}/12 aulas validadas nesta sessão');self.canvas.yview_moveto(0)
        getattr(self,'show_'+page)()
        self.root.after_idle(self.reflow_header)
    def show_aula(self):
        c=self.card();self.title(c,'O que é uma receita para uma IA?');self.para(c,'É uma sequência reutilizável de instruções. Exemplo: observar → conferir → salvar. Uma IA pode reaproveitar essa sequência quando encontra outro problema semelhante. A fábrica é um motor independente, desenvolvido para futura integração com a memória do NERAEL.')
        self.para(c,'O que você fornece: exemplos de antes/depois, ações com requisitos, registros de procedimentos ou grafos de dependência. O que recebe: uma hipótese estruturada, evidências, validações e limitações.')
        c=self.card();self.title(c,'Como usar a área de trabalho');
        for s in ['1. Escolha o motor conforme o tipo de problema. Para começar, escolha o primeiro: descobrir padrões.','2. Digite exemplos de entrada => saída, importe JSON ou clique em Exemplo.','3. Clique em Gerar receita. O motor real analisa os dados.','4. Confira o resultado, suas evidências e limitações. Salve um candidato ou exporte o resultado.','5. Abra Catálogo local para consultar o que você salvou. O Modo aula é opcional e não altera o trabalho em andamento.']:self.para(c,s)
        self.btn(c,'Voltar ao programa',self.back_to_work,True).pack(anchor='w',pady=8)
        c=self.card();self.title(c,'O que ainda não faz');self.para(c,'Não interpreta fotos, vídeos ou áudios brutos; exige observações previamente extraídas. Não comprova causalidade, não executa programas externos e não envia dados pela internet. Uma validação empírica não garante que uma receita funcione em todos os casos.')
    def show_lab(self):
        c=self.card();self.title(c,'Escolha um cenário para aprender');self.para(c,'Cada aula tem situação, dados, pergunta, execução real e verificação do resultado. Não é necessário editar JSON. As aulas não gravam receitas no catálogo automaticamente.')
        grid=tk.Frame(c,bg=CARD);grid.pack(fill='x');grid.columnconfigure(0,weight=1);grid.columnconfigure(1,weight=1)
        for i,(k,a) in enumerate(AULAS.items()):
            f=tk.Frame(grid,bg=INSET,highlightthickness=1,highlightbackground=LINE);f.grid(row=i//2,column=i%2,sticky='nsew',padx=5,pady=5);self.label(f,f'{i+1:02d}  '+a[0],11,TEXT,True,bg=INSET,wrap=270).pack(fill='x',padx=12,pady=(11,3));self.label(f,('Validado nesta sessão' if self.progress[k]['motor_aprovado'] else 'Divergência registrada') if k in self.progress else 'Aula interativa',9,(GREEN if self.progress[k]['motor_aprovado'] else RED) if k in self.progress else MUTED,bg=INSET).pack(anchor='w',padx=12);self.btn(f,'Abrir cenário  →',lambda k=k:self.start(k)).pack(anchor='w',padx=12,pady=9)
        self.btn(c,'Exportar relatório da sessão',self.export_progress).pack(anchor='w',pady=(12,0))
    def start(self,k,variant=0):
        if self.busy:return
        if self.page=='oficina':self.go('lab')
        self.mode=k;self.variant=variant;self.step=0;self.answer.set(-1);self.result=None;self.result_mode=None;self.lesson_data,self.lesson=cenario(k,variant);self.go('lesson')
    def show_lesson(self):self.render_lesson()
    def render_lesson(self):
        c=self.card();a=self.lesson;self.para(c,f'AULA {list(AULAS).index(self.mode)+1:02d}/12   •   ETAPA {self.step+1}/3',GOLD,10,True);self.title(c,a[0]);self.para(c,'1  Entender e prever    →    2  Testar o motor    →    3  Conferir e aprender',PURPLE,11,True)
        if self.step==0:
            self.para(c,'Situação',TEXT,12,True);self.para(c,a[1]);self.para(c,'Dados fornecidos',TEXT,12,True);self.para(c,a[2]);self.para(c,a[3],GOLD,13,True)
            for i,opt in enumerate(a[4]):
                radio=attach(tk.Radiobutton(c,text=opt,variable=self.answer,value=i,bg=INSET,fg=TEXT,activebackground=INSET,activeforeground=GOLD,selectcolor=SIDE,anchor='w',justify='left',wraplength=700,padx=10,pady=10,font=('Segoe UI',11)), 'Selecione esta previsão: '+opt)
                radio.pack(fill='x',pady=3);radio.bind('<Configure>',lambda e,r=radio:r.configure(wraplength=max(80,e.width-54)),add='+')
            b=self.bar(c);self.btn(b,'Continuar para o teste  →',self.next_prediction,True).pack(side='left');self.btn(b,'Voltar aos cenários',lambda:self.go('lab')).pack(side='left',padx=8)
        elif self.step==1:
            self.para(c,'Sua previsão: '+a[4][self.answer.get()],TEXT,13,True);self.para(c,'Agora a fábrica receberá os dados estruturados por trás deste exemplo. O resultado vem do motor real, não de uma resposta pronta. O teste não grava no catálogo.');self.status=self.para(c,'Pronto para testar.',GOLD,12,True);b=self.bar(c);self.run_btn=self.btn(b,'Testar a fábrica',lambda:self.run(self.mode,self.lesson_data,True),True);self.run_btn.pack(side='left');self.btn(b,'Voltar',lambda:self.lesson_step(0)).pack(side='left',padx=8)
        else:
            ok=verificar(self.mode,self.lesson_data,self.result);correct=self.answer.get()==a[5];self.para(c,'TESTE DO MOTOR: '+('APROVADO' if ok else 'DIVERGIU DO ESPERADO'),GREEN if ok else RED,14,True);self.para(c,'Sua previsão: '+('correta' if correct else 'diferente — veja a explicação'),GOLD,12,True);self.para(c,'Resposta esperada: '+a[4][a[5]],TEXT,12,True);self.para(c,resumo(self.mode,self.result),TEXT,12,True);
            if self.mode=='sintetizar' and ok:
                from mrc import aplicar
                nova='computador';self.para(c,'Experimente uma palavra nova: '+nova+' → '+aplicar(self.result['resultado']['passos'],nova),GOLD,12,True)
            self.para(c,a[6]);self.para(c,self.result.get('aviso','Resultado de simulação; não executa ações reais.'))
            b=self.bar(c);self.btn(b,'Próxima aula  →',self.next_lesson,True).pack(side='left');self.btn(b,'Ver dados técnicos',lambda:self.details(self.result)).pack(side='left',padx=8);self.btn(b,'Exportar teste',self.export_progress).pack(side='left')
            if self.mode in ('sintetizar','parametricas','replanejar'):self.btn(c,'Gerar outra variação deste cenário',lambda:self.start(self.mode,(self.variant+1)%3)).pack(anchor='w',pady=(10,0))
            self.para(c,'Comentário do beta tester (opcional)',TEXT,11,True); note=tk.Text(c,height=3,bg=INSET,fg=TEXT,insertbackground=TEXT,relief='flat',wrap='word',padx=8,pady=6);note.pack(fill='x');attach(note,'Registre observações opcionais sobre o resultado da aula.');note.insert('1.0',self.progress[self.mode].get('observacao_beta',''));note.bind('<KeyRelease>',lambda e:self.progress[self.mode].update(observacao_beta=note.get('1.0','end-1c')))
    def next_prediction(self):
        if self.answer.get()<0:messagebox.showinfo('Escolha uma resposta','Selecione uma das três opções para continuar.');return
        self.lesson_step(1)
    def lesson_step(self,step):self.step=step;self.go('lesson')
    def next_lesson(self):
        i=list(AULAS).index(self.mode)+1
        if i==len(AULAS):self.go('lab')
        else:self.start(list(AULAS)[i])
    def show_oficina(self):
        saved=self.workspace
        self.mode=saved['mode'] if saved else 'sintetizar'
        self.result=None;self.result_mode=None
        c=self.card();self.para(c,'MOTOR DE PROCESSAMENTO  /  12 MOTORES DISPONÍVEIS',GOLD,10,True)
        names=[f'{i+1:02d} — {a[0]}' for i,a in enumerate(AULAS.values())];self.selection=ttk.Combobox(c,values=names,state='readonly');self.selection.current(list(AULAS).index(self.mode));self.selection.pack(fill='x',pady=(2,4));attach(self.selection,'Escolha o motor adequado ao tipo de dados e ao objetivo da receita.');self.selection.bind('<<ComboboxSelected>>',lambda e:self.change_mode());self.helptext=self.para(c,AULAS[self.mode][1],MUTED,10)
        board=tk.Frame(self.body,bg=BG);self.office_board=board;board.pack(fill='x',padx=26,pady=(0,14));board.columnconfigure(0,weight=1,uniform='panels');board.columnconfigure(1,weight=1,uniform='panels')
        def panel():
            outer=tk.Frame(board,bg=CARD,highlightbackground=LINE,highlightthickness=1)
            inner=tk.Frame(outer,bg=CARD);inner.pack(fill='both',expand=True,padx=16,pady=14)
            return outer,inner
        left,c=panel();right,out=panel();self.office_panels=(left,right)
        def layout(e):
            wide=e.width>=880
            if getattr(board,'wide',None)==wide:return
            board.wide=wide
            if hasattr(self,'input') and self.input.winfo_exists():self.input.configure(height=9 if wide else 6)
            for p in (left,right):p.grid_forget()
            left.grid(row=0,column=0,columnspan=1 if wide else 2,sticky='nsew',padx=(0,7) if wide else 0,pady=(0,0 if wide else 12))
            right.grid(row=0 if wide else 1,column=1 if wide else 0,columnspan=1 if wide else 2,sticky='nsew',padx=(7,0) if wide else 0)
        board.bind('<Configure>',layout);layout(type('Size',(),{'width':self.canvas.winfo_width()-52})())
        self.para(c,'01  /  ENTRADA',GOLD,10,True);self.title(c,'Dados para análise');self.formattext=self.para(c,'',MUTED,10)
        edit=tk.Frame(c,bg=INSET,highlightbackground=LINE,highlightthickness=1);edit.pack(fill='both',expand=True)
        self.input=tk.Text(edit,height=9,width=1,bg=INSET,fg=TEXT,insertbackground=TEXT,relief='flat',font=('Consolas',11),wrap='word',padx=12,pady=10,undo=True);sb=ttk.Scrollbar(edit,orient='vertical',command=self.input.yview);sb.pack(side='right',fill='y');self.input.configure(yscrollcommand=sb.set);self.input.pack(side='left',fill='both',expand=True);attach(self.input,'Digite ou cole dados no formato descrito acima. Use Exemplo se precisar de um modelo.');attach(sb,'Role os dados de entrada verticalmente.')
        self.input.configure(height=9 if board.wide else 6)
        self.fill_input()
        if saved:self.input.delete('1.0','end');self.input.insert('1.0',saved['raw'])
        self.input.edit_modified(False);self.input.bind('<<Modified>>',self.input_modified)
        b=self.bar(c);self.btn(b,'Exemplo',self.fill_input).pack(side='left');self.btn(b,'Importar JSON',self.import_data).pack(side='left',padx=6);self.btn(b,'Limpar',self.clear_input).pack(side='left')
        self.run_btn=self.btn(c,'Gerar receita  →',self.run_custom,True);self.run_btn.pack(fill='x',pady=(12,0))
        self.status=self.para(c,'Pronto para analisar.',GOLD,10,True)
        self.para(out,'02  /  SAÍDA',GOLD,10,True);self.title(out,'Resultado e evidências');self.para(out,'O resultado é uma receita candidata, com validação e limitações.',MUTED,10)
        result_box=tk.Frame(out,bg=INSET,highlightbackground=LINE,highlightthickness=1);result_box.pack(fill='both',expand=True)
        self.output=self.label(result_box,'Nenhuma análise realizada.',11,TEXT,bg=INSET,wrap=300);self.output.pack(fill='both',expand=True,padx=12,pady=12);self.output.configure(anchor='nw');result_box.bind('<Configure>',lambda e:self.output.configure(wraplength=max(150,e.width-28)))
        b=self.bar(out);self.detail_btn=self.btn(b,'Ver JSON',lambda:self.details(self.result));self.detail_btn.pack(side='left');self.export_btn=self.btn(b,'Exportar',lambda:self.export_json(self.result,'receita.json'));self.export_btn.pack(side='left',padx=6)
        self.save_btn=self.btn(out,'Salvar no catálogo',self.save_result,True);self.save_btn.pack(fill='x',pady=(12,0));self.set_result_buttons(False)
        if saved:
            self.result=saved['result'];self.result_mode=saved['result_mode'];self.output.configure(text=saved['output']);self.status.configure(text=saved['status'],fg=saved['status_fg']);self.set_result_buttons(self.result is not None)
            if saved['saved']:self.save_btn.configure(state='disabled',bg='#392d4c')
        foot=self.card();self.para(foot,'ARMAZENAMENTO LOCAL  •  Os candidatos só são gravados quando você clicar em Salvar no catálogo.',MUTED,10)
    def clear_input(self):
        if not self.busy:self.input.delete('1.0','end')
    def input_modified(self,event):
        if self.input.edit_modified():
            self.input.edit_modified(False)
            if self.result is not None and not self.busy:
                self.result=None;self.result_mode=None;self.set_result_buttons(False);self.output.configure(text="Dados alterados. Execute uma nova análise.");self.status.configure(text='Pronto para analisar.',fg=GOLD)
    def set_result_buttons(self,on):
        for b in (self.save_btn,self.detail_btn,self.export_btn):b.configure(state='normal' if on else 'disabled')
        if on and self.result.get('estado_publicacao')!='candidato':self.save_btn.configure(state='disabled')
        self.save_btn.configure(bg=GOLD if self.save_btn.cget('state')=='normal' else '#392d4c')
    def change_mode(self):
        if self.busy:self.selection.current(list(AULAS).index(self.mode));return
        self.mode=list(AULAS)[self.selection.current()];self.helptext.configure(text=AULAS[self.mode][1]);self.fill_input();self.result=None;self.result_mode=None;self.output.configure(text='Nenhuma análise realizada.');self.set_result_buttons(False)
    def fill_input(self):
        if self.busy:return
        d,_=cenario(self.mode);self.formattext.configure(text='Um par por linha: entrada => saída (mínimo 3 entradas diferentes)' if self.mode=='sintetizar' else 'Dados estruturados (JSON). Edite o exemplo ou importe seus dados.');self.input.delete('1.0','end');self.input.insert('1.0','\n'.join(f'{a} => {b}' for a,b in d) if self.mode=='sintetizar' else dump(d))
    def import_data(self):
        if self.busy:return
        p=filedialog.askopenfilename(filetypes=[('Dados JSON','*.json')]);
        if not p:return
        try:
            if Path(p).stat().st_size>2_000_000:raise ValueError('Arquivo maior que 2 MB.')
            d=json.loads(Path(p).read_text(encoding='utf-8-sig'));self.input.delete('1.0','end');self.input.insert('1.0',dump(d))
        except Exception as e:messagebox.showerror('Não foi possível importar',str(e))
    def run_custom(self):
        if self.busy:return
        try:
            raw=self.input.get('1.0','end-1c');
            if self.mode=='sintetizar' and not raw.lstrip().startswith('['):
                d=[]
                for line in raw.splitlines():
                    if not line.strip():continue
                    if '=>' not in line:raise ValueError('Use entrada => saída em cada linha.')
                    d.append([s.strip() for s in line.split('=>',1)])
            else:d=json.loads(raw)
            self.result=None;self.set_result_buttons(False);self.output.configure(text='Analisando…');self.run(self.mode,d,False)
        except Exception as e:messagebox.showerror('Revise a entrada',str(e))
    def run(self,m,d,lesson):
        if self.busy:return
        self.busy=True;self.run_btn.configure(state='disabled');
        if not lesson:self.input.configure(state='disabled')
        self.status.configure(text='Analisando os dados…',fg=GOLD);generation=self.generation
        def work():
            try:self.q.put((generation,m,d,lesson,processar(m,d),None))
            except Exception as e:self.q.put((generation,m,d,lesson,None,str(e)))
        threading.Thread(target=work,daemon=True).start()
    def poll(self):
        try:
            while True:
                gen,m,d,lesson,r,err=self.q.get_nowait();self.busy=False
                if gen!=self.generation:continue
                self.run_btn.configure(state='normal')
                if not lesson:self.input.configure(state='normal')
                if err:
                    self.status.configure(text='Falha: '+err,fg=RED)
                    if lesson:self.history.append({'motor':m,'variante':self.variant,'previsao':self.answer.get(),'motor_aprovado':False,'entrada':d,'erro':err})
                    continue
                self.result=r;self.result_mode=m
                if lesson:
                    ok=verificar(m,d,r);self.progress[m]={'motor':m,'variante':self.variant,'previsao':self.answer.get(),'resposta_esperada':self.lesson[5],'motor_aprovado':ok,'entrada':d,'resultado':r,'observacao_beta':''};self.history.append(self.progress[m]);self.lesson_step(2)
                else:self.output.configure(text=resumo(m,r)+'\n\n'+r.get('aviso','Simulação, sem execução externa.'));self.status.configure(text='Análise concluída.',fg=GREEN);self.set_result_buttons(True)
        except queue.Empty:pass
        self.root.after(75,self.poll)
    def save_result(self):
        if self.result and self.result.get('estado_publicacao')=='candidato':
            try:ident=catalogo().salvar(self.result);messagebox.showinfo('Salvo','Receita candidata armazenada localmente.\nID: '+ident[:16]);self.save_btn.configure(state='disabled',bg='#392d4c')
            except Exception as e:messagebox.showerror('Erro de gravação',str(e))
    def show_catalogo(self):
        c=self.card();self.title(c,'Receitas salvas neste computador');self.para(c,'O catálogo é local e preservado entre atualizações. Aulas não poluem este acervo; salve candidatos pela Oficina quando desejar.')
        try:rows=catalogo().listar()
        except Exception as e:self.para(c,str(e),RED);return
        self.para(c,f'{len(rows)} registros exibidos (até 200 recentes)',GOLD,11,True)
        lb=tk.Listbox(c,height=12,bg=INSET,fg=TEXT,selectbackground=LINE,relief='flat',font=('Segoe UI',11));lb.pack(fill='x');attach(lb,'Selecione uma receita salva e clique em Ver selecionada.');
        for r in rows:lb.insert('end',r['receita'].get('tipo','receita')+'  •  '+r['id'][:16])
        b=self.bar(c);self.btn(b,'Ver selecionada',lambda:self.details(rows[lb.curselection()[0]]['receita']) if lb.curselection() else None).pack(side='left');self.btn(b,'Exportar catálogo',lambda:self.export_json(rows,'catalogo.json')).pack(side='left',padx=8);self.btn(b,'Atualizar',lambda:self.go('catalogo')).pack(side='left')
    def details(self,data):
        if data is None:return
        w=tk.Toplevel(self.root);w.title('Dados técnicos • Fábrica de Receitas');w.geometry('%dx%d'%fitted_size(w,800,590));w.configure(bg=BG);t=tk.Text(w,bg=INSET,fg=TEXT,font=('Consolas',11),wrap='word',padx=14,pady=10);t.pack(fill='both',expand=True,padx=14,pady=14);t.insert('1.0',dump(data));t.configure(state='disabled');attach(t,'Dados técnicos completos, somente leitura.');self.btn(w,'Fechar',w.destroy).pack(pady=(0,12))
    def export_json(self,data,name):
        if data is None:return
        p=filedialog.asksaveasfilename(defaultextension='.json',initialfile=name,filetypes=[('JSON','*.json')]);
        if p:
            try:Path(p).write_text(dump(data),encoding='utf-8')
            except Exception as e:messagebox.showerror('Erro de exportação',str(e))
    def export_progress(self):self.export_json({'versao':VERSION,'aulas':self.history,'observacao':'Resultados de testes guiados desta sessão; não prova geral.'},'relatorio-beta.json')


def main():
    p=argparse.ArgumentParser();p.add_argument('--self-test',metavar='ARQUIVO');p.add_argument('--ui-self-test',metavar='ARQUIVO');args=p.parse_args()
    if args.ui_self_test:
        from desktop_smoke import run_ui
        setup_identity()
        try:
            out=run_ui(App,tk)
        except Exception:
            Path(args.ui_self_test).write_text(dump({'aprovado':False,'erro':traceback.format_exc()}),encoding='utf-8')
            return 1
        Path(args.ui_self_test).write_text(dump(out),encoding='utf-8');return 0
    if args.self_test:
        out={}
        for m in MODOS:
            d,_=cenario(m);out[m]=verificar(m,d,processar(m,d))
        Path(args.self_test).write_text(dump(out),encoding='utf-8');return 0 if all(out.values()) else 1
    setup_identity();root=janela_desktop(tk.Tk(className='FabricaReceitas'));App(root);root.mainloop();return 0
if __name__=='__main__':sys.exit(main())
