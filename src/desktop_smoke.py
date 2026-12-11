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
     root.geometry('1360x820');root.update();assert app.body.winfo_width()>880
     root.geometry('900x650');root.update();assert app.body.winfo_width()>0 and app.run_btn.winfo_exists()
     app.clear_input();root.update();assert app.input.get('1.0','end-1c')==''
     root.destroy();return ({'abertura_operacional':True,'botoes_superiores':True,'aulas':12,'previsoes_corretas_e_incorretas':True,'catalogo_isolado':True,'rascunho_e_resultado_preservados':True,'retorno_catalogo':True,'salvamento_preservado':True,'invalidacao_apos_edicao':True,'janela_minima':'900x650','tooltips_controles':True})
