"""Native UI smoke test, isolated from real catalog data."""
import os,tempfile,time
from desktop_core import AULAS,catalogo

def run_ui(App,tk):
    with tempfile.TemporaryDirectory() as tmp:
     os.environ['FABRICA_DADOS']=tmp
     root=tk.Tk();app=App(root);root.update()
     def wait():
      end=time.monotonic()+15
      while app.busy and time.monotonic()<end:root.update();time.sleep(.02)
      root.update();assert not app.busy
     assert app.page=='oficina' and set(app.nav)=={'oficina','catalogo'}
     assert not app.back_button.winfo_manager() and not app.count.winfo_manager()
     assert app.guide_button.winfo_ismapped() and app.lesson_button.winfo_ismapped()
     def check_tooltips(w):
      if isinstance(w,(tk.Button,tk.Radiobutton,tk.Text,tk.Listbox)):
       assert getattr(w,'tooltip_text',''),str(w)
      for child in w.winfo_children():check_tooltips(child)
     check_tooltips(root)
     assert app.selection.tooltip_text
     # A user can immediately work, without entering any tutorial.
     app.run_btn.invoke();wait();assert app.result and app.save_btn.cget('state')=='normal'
     raw=app.input.get('1.0','end-1c');result=app.result;mode=app.mode
     app.guide_button.invoke();root.update();assert app.page=='aula' and app.back_button.winfo_ismapped()
     app.back_button.invoke();root.update();assert app.page=='oficina' and app.input.get('1.0','end-1c')==raw and app.result==result
     app.lesson_button.invoke();root.update();assert app.page=='lab'
     for i,(m,a) in enumerate(AULAS.items()):
      app.start(m);root.update();check_tooltips(root);app.answer.set(a[5] if i%2==0 else (a[5]+1)%3);app.next_prediction();root.update();assert app.step==1
      app.run_btn.invoke();wait();assert app.step==2 and app.progress[m]['motor_aprovado'];assert app.result;check_tooltips(root)
     assert len(app.history)==12 and not catalogo().listar()
     app.back_button.invoke();root.update();assert app.page=='oficina' and app.mode==mode and app.result==result and app.input.get('1.0','end-1c')==raw
     assert app.save_btn.cget('state')=='normal'
     catalogo().salvar(app.result);app.save_btn.configure(state='disabled');assert len(catalogo().listar())==1
     app.go('catalogo');root.update();assert app.page=='catalogo';check_tooltips(root)
     app.guide_button.invoke();root.update();app.back_button.invoke();root.update();assert app.page=='catalogo'
     app.go('oficina');root.update();assert app.result==result and app.save_btn.cget('state')=='disabled'
     app.input.insert('end','\nnovo => OVON');root.update();assert app.result is None and app.save_btn.cget('state')=='disabled'
     draft=app.input.get('1.0','end-1c');app.lesson_button.invoke();root.update();app.back_button.invoke();root.update();assert app.input.get('1.0','end-1c')==draft and app.result is None
     # Native window managers can clamp or asynchronously apply requests. Test
     # actual allocated pixels, panel arrangement and accessible controls.
     from desktop import fitted_size
     def settle():
      previous=None;stable=0;start=time.monotonic()
      while time.monotonic()-start<5:
       root.update_idletasks();root.update();time.sleep(.05)
       now=(root.winfo_width(),root.winfo_height(),app.canvas.winfo_width(),app.body.winfo_width())
       stable=stable+1 if now==previous else 0;previous=now
       if stable>=5 and time.monotonic()-start>=.6:return
      raise AssertionError(f'Window layout did not settle: {previous}')
     def visible_inside(widget,parent):
      assert widget.winfo_ismapped(),f'Hidden control: {widget}'
      x=widget.winfo_rootx()-parent.winfo_rootx();y=widget.winfo_rooty()-parent.winfo_rooty()
      assert x>=-2 and y>=-2 and x+widget.winfo_width()<=parent.winfo_width()+2 and y+widget.winfo_height()<=parent.winfo_height()+2, f'Clipped control: {widget}, pos={(x,y)}, size={(widget.winfo_width(),widget.winfo_height())}, parent={(parent.winfo_width(),parent.winfo_height())}'
      assert widget.winfo_width()>=min(widget.winfo_reqwidth(),parent.winfo_width()-12)-2,f'Compressed control: {widget}'
     sizes=[]
     for requested in ((1360,820),(900,650)):
      width,height=fitted_size(root,*requested)
      root.geometry(f'{width}x{height}');settle()
      board=app.office_board;left,right=app.office_panels
      assert app.canvas.winfo_width()>0 and abs(app.body.winfo_width()-app.canvas.winfo_width())<=2
      assert board.winfo_width()>100 and app.run_btn.winfo_exists()
      assert left.winfo_ismapped() and right.winfo_ismapped()
      expected_wide=board.winfo_width()>=880
      assert bool(board.wide)==expected_wide,(board.winfo_width(),board.wide)
      assert int(right.grid_info()['row'])==(0 if expected_wide else 1)
      assert int(right.grid_info()['column'])==(1 if expected_wide else 0)
      for b in (app.guide_button,app.lesson_button):visible_inside(b,app.header)
      sizes.append({'requested':list(requested),'fitted':[width,height],'actual':[root.winfo_width(),root.winfo_height()],'workspace':board.winfo_width(),'layout':'columns' if expected_wide else 'stacked'})
      app.lesson_button.invoke();settle()
      for b in (app.guide_button,app.lesson_button,app.back_button):visible_inside(b,app.header)
      app.back_button.invoke();settle()
      assert app.page=='oficina' and app.input.get('1.0','end-1c')==draft
     print(f'QA geometry: screen={root.winfo_screenwidth()}x{root.winfo_screenheight()}, layouts={sizes}',flush=True)
     app.clear_input();root.update();assert app.input.get('1.0','end-1c')==''
     root_minimum=root.minsize();root.destroy();return ({'abertura_operacional':True,'botoes_superiores':True,'aulas':12,'previsoes_corretas_e_incorretas':True,'catalogo_isolado':True,'rascunho_e_resultado_preservados':True,'retorno_catalogo':True,'salvamento_preservado':True,'invalidacao_apos_edicao':True,'janela_minima':list(root_minimum),'geometrias':sizes,'tooltips_controles':True})
