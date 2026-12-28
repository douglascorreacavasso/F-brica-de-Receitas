"""Contextual help for Tk controls; never changes input or invokes a command."""
import tkinter as tk

BUTTON_HELP = {
    'Explorar com CAIN': 'Explora alternativas criativas com validacao nativa e memoria isolada; nao salva no catalogo.',
    'Criar receita': 'Abre a oficina de análise dos 12 motores.',
    'Catálogo local': 'Consulta as receitas que você salvou no computador.',
    'Como funciona?': 'Explica o objetivo do programa e como começar, sem alterar seus dados.',
    'Modo aula': 'Abre os exercícios opcionais usando os motores reais, sem gravar no catálogo.',
    'Voltar ao programa': 'Retorna à área de trabalho e restaura o rascunho e o resultado.',
    'Abrir cenário': 'Inicia uma aula guiada com uma situação e uma previsão.',
    'Exportar relatório da sessão': 'Salva os resultados e comentários das aulas em JSON.',
    'Continuar para o teste': 'Confirma a previsão e apresenta a etapa de teste.',
    'Voltar aos cenários': 'Retorna à lista de aulas disponíveis.',
    'Testar a fábrica': 'Executa o motor real com os dados da aula, sem salvar receitas.',
    'Voltar': 'Retorna à etapa anterior da aula.',
    'Próxima aula': 'Avança para o próximo cenário disponível.',
    'Ver dados técnicos': 'Exibe os dados e evidências produzidos pelo motor.',
    'Exportar teste': 'Exporta os testes da sessão e as observações do beta tester.',
    'Gerar outra variação deste cenário': 'Troca os exemplos do cenário mantendo o mesmo objetivo de aprendizado.',
    'Exemplo': 'Preenche o editor com os dados de exemplo do motor selecionado, substituindo a entrada atual.',
    'Importar JSON': 'Abre um arquivo JSON local para análise pelo motor selecionado.',
    'Limpar': 'Apaga a entrada atual; não apaga receitas do catálogo.',
    'Gerar receita': 'Analisa a entrada com o motor escolhido e apresenta uma receita candidata.',
    'Ver JSON': 'Mostra o resultado estruturado completo da análise atual.',
    'Exportar': 'Salva o resultado da análise em um arquivo JSON escolhido por você.',
    'Salvar no catálogo': 'Grava a receita candidata no banco local para consulta posterior.',
    'Ver selecionada': 'Abre os dados da receita selecionada no catálogo.',
    'Exportar catálogo': 'Exporta as receitas listadas no catálogo para um arquivo JSON.',
    'Atualizar': 'Recarrega os registros armazenados no catálogo local.',
    'Fechar': 'Fecha somente esta janela de detalhes.'
}

def attach(widget, description):
    widget.tooltip_text = description
    state = {'job': None, 'popup': None}
    def hide(event=None):
        try:
            if state['job'] is not None:
                widget.after_cancel(state['job'])
            if state['popup'] is not None:
                state['popup'].destroy()
        except tk.TclError:
            pass
        state.update(job=None,popup=None)
    def show():
        state['job'] = None
        if not widget.winfo_exists() or not widget.winfo_ismapped():
            return
        tip=tk.Toplevel(widget)
        state['popup']=tip
        tip.wm_overrideredirect(True)
        tk.Label(tip,text=description,bg='#312640',fg='#f4f0fa',justify='left',wraplength=310,padx=10,pady=7,relief='solid',borderwidth=1).pack()
        tip.update_idletasks()
        x=max(0,min(widget.winfo_rootx(),widget.winfo_screenwidth()-tip.winfo_reqwidth()-8))
        y=widget.winfo_rooty()+widget.winfo_height()+5
        if y+tip.winfo_reqheight()>widget.winfo_screenheight():
            y=max(0,widget.winfo_rooty()-tip.winfo_reqheight()-5)
        tip.wm_geometry(f'+{x}+{y}')
    def schedule(event=None):
        hide()
        state['job']=widget.after(500,show)
    def keyboard(event=None):
        hide();show()
        return 'break'
    widget.bind('<Enter>',schedule,add='+')
    widget.bind('<Leave>',hide,add='+')
    widget.bind('<FocusOut>',hide,add='+')
    widget.bind('<ButtonPress>',hide,add='+')
    widget.bind('<Destroy>',hide,add='+')
    widget.bind('<F1>',keyboard,add='+')
    widget.bind('<Escape>',hide,add='+')
    return widget

def button_help(widget, title):
    key=title.replace('→','').strip()
    return attach(widget, BUTTON_HELP[key]+'  (F1: ajuda)')
