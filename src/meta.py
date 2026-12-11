# -*- coding: utf-8 -*-
"""MMC-28.1 — Motor de Metacognição (Claude, 11/11/2026). O 4º motor: aprende COMO os outros três devem aprender.

Faz quatro coisas, todas guardadas na experiência (um JSON que pode ser levado para o Nerael depois):
1. escolha de estratégia por aprendizado de máquina (bandido UCB1): cada motor tem variações de método (tolerância, rigor por
   literal, profundidade da busca). Toda tarefa usa a melhor até agora e, de vez em quando, testa outra no MESMO dado. A recompensa
   é o acerto em casos que o motor não usou (holdout), não o acerto no treino;
2. transferência: fórmula, regra ou receita já validada num modelo entra na biblioteca e é testada primeiro no próximo modelo.
   Se explicar os dados, economiza a busca inteira; se não, a busca roda normalmente (a biblioteca nunca vira verdade imposta);
3. autoconhecimento: prevê se a hipótese vai se confirmar (pelo acerto no treino e pela quantidade de dados) e mede o próprio
   erro de previsão (Brier). Quando a confiança é baixa o resultado sai marcado 'nao_sei' em vez de fingir certeza;
4. histórico por modelo e por habilidade, para o relatório e para a próxima rodada.
Nada aqui executa código de fora: só as operações registradas dos três motores."""
from __future__ import annotations

import json
import math
import os
import random
import time
from pathlib import Path

import numpy as np

import mfo
import mre
import mrc

BRACOS = {
    'mfo': [{'tol_abs': 0.05, 'max_nos': 7}, {'tol_abs': 0.5, 'max_nos': 7}, {'tol_abs': 0.05, 'max_nos': 5}, {'tol_abs': 1.0, 'max_nos': 5}],
    'mre': [{'custo_literal': 0.6, 'max_termos': 3}, {'custo_literal': 0.35, 'max_termos': 3}, {'custo_literal': 0.9, 'max_termos': 2},
            {'custo_literal': 0.6, 'max_termos': 2}],
    'mrc': [{'max_passos': 4}, {'max_passos': 3}, {'max_passos': 2}],
}


class Metacognicao:
    def __init__(self, caminho=None, explorar=0.15, semente=29):
        self.caminho = Path(caminho) if caminho else None
        self.explorar = explorar
        self.rng = random.Random(semente)
        self.exp = {'versao': 'MMC-28.1', 'bracos': {m: [{'config': c, 'n': 0, 'soma': 0.0} for c in cs] for m, cs in BRACOS.items()},
                    'biblioteca': {'mfo': [], 'mre': [], 'mrc': []}, 'previsoes': [], 'historico': [],
                    'contagem': {'tarefas': 0, 'transferencias': 0, 'buscas': 0, 'nao_sei': 0}}
        if self.caminho and self.caminho.exists():
            self.exp = json.loads(self.caminho.read_text(encoding='utf-8'))

    # ------------------------------------------------------------------ persistência
    def salvar(self):
        if not self.caminho:
            return
        tmp = self.caminho.with_suffix('.tmp')
        tmp.write_text(json.dumps(self.exp, ensure_ascii=False, indent=1, default=str), encoding='utf-8')
        os.replace(tmp, self.caminho)

    # ------------------------------------------------------------------ 1. bandido UCB1
    def _escolher(self, motor):
        bs = self.exp['bracos'][motor]
        total = sum(b['n'] for b in bs) + 1
        for i, b in enumerate(bs):
            if b['n'] == 0:
                return i
        return max(range(len(bs)), key=lambda i: bs[i]['soma'] / bs[i]['n'] + math.sqrt(2 * math.log(total) / bs[i]['n']) * 0.3)

    def _premiar(self, motor, i, r):
        b = self.exp['bracos'][motor][i]
        b['n'] += 1
        b['soma'] += float(r)

    # ------------------------------------------------------------------ 3. autoconhecimento
    @staticmethod
    def _confianca(acerto_treino, n):
        if acerto_treino is None:
            return 0.0
        return float(max(0.0, min(1.0, (acerto_treino - 0.5) * 2)) * (1 - math.exp(-n / 15)))

    def _registrar_previsao(self, conf, confirmou):
        self.exp['previsoes'].append([round(conf, 3), int(confirmou)])
        self.exp['previsoes'] = self.exp['previsoes'][-5000:]

    def calibracao(self):
        p = self.exp['previsoes']
        if not p:
            return None
        return {'n': len(p), 'brier': round(float(np.mean([(c - y) ** 2 for c, y in p])), 4),
                'confirmadas': round(float(np.mean([y for _, y in p])), 4)}

    # ------------------------------------------------------------------ execução de um motor com uma config
    @staticmethod
    def _rodar(motor, cfg, dados, semente):
        if motor == 'mfo':
            return mfo.MotorFormulas(tol_abs=cfg['tol_abs'], semente=semente).descobrir(dados, max_nos=cfg['max_nos'])
        if motor == 'mre':
            return mre.MotorRegras(semente=semente).induzir(dados, custo_literal=cfg['custo_literal'], max_termos=cfg['max_termos'],
                                                            min_acerto=0.85)
        return mrc.MotorReceitas(semente=semente).sintetizar(dados, max_passos=cfg['max_passos'])

    @staticmethod
    def _nota(h):
        if not h or h.estado == 'rejeitado' or h.acerto_holdout is None:
            return 0.0
        return float(h.acerto_holdout)

    # ------------------------------------------------------------------ 2. transferência
    def _testar_biblioteca(self, motor, dados):
        melhor = None
        for item in self.exp['biblioteca'][motor][-300:]:
            if motor == 'mfo':
                e = item['expr']
                ex = _expr_de_json(e)
                x = np.array([a for a, _ in dados], float); y = np.array([b for _, b in dados], float)
                acc = float(mfo._bate(ex.avaliar(x), y, 0.05, 1e-6).mean())
            elif motor == 'mre':
                ds = [(a, r) for a, r in dados if r is not None]
                chaves = {l[0] for t in item['termos'] for l in t}
                if not ds or not chaves <= set(ds[0][0]):
                    continue  # regra fala de atributos que estes dados não têm
                f = mre.MotorRegras.funcao(mre.Regra('b', tuple(tuple(tuple(l) for l in t) for t in item['termos']), 'sim'))
                acc = sum(f(a) == r for a, r in ds) / len(ds)
                base = max(sum(r for _, r in ds), sum(not r for _, r in ds)) / len(ds)
                if acc < base + 0.05:
                    continue  # não é melhor que chutar sempre a resposta mais comum
            else:
                acc = sum(mrc.aplicar(item['passos'], a) == b for a, b in dados) / max(1, len(dados))
            if acc >= 0.9 and (melhor is None or acc > melhor[1]):
                melhor = (item, acc)
        return melhor

    def _guardar(self, motor, h, origem):
        if motor == 'mfo':
            item = {'expr': _expr_para_json(h.expressao), 'texto': h.texto}
            chave = h.texto
        elif motor == 'mre':
            item = {'termos': [list(map(list, t)) for t in h.regra.termos], 'texto': h.regra.texto()}
            chave = item['texto']
        else:
            item = {'passos': list(h.passos), 'texto': ' -> '.join(h.passos)}
            chave = item['texto']
        bib = self.exp['biblioteca'][motor]
        for b in bib:
            if b['texto'] == chave:
                b['usos'] = b.get('usos', 1) + 1
                b.setdefault('origens', []).append(origem)
                b['origens'] = b['origens'][-20:]
                return
        item.update({'usos': 1, 'origens': [origem]})
        bib.append(item)

    # ------------------------------------------------------------------ fluxo principal
    def resolver(self, motor, dados, origem='', semente=0):
        """devolve (hipótese, relatório). dados: pares (x,y) | (atributos, bool) | (entrada, saída)."""
        t0 = time.perf_counter()
        self.exp['contagem']['tarefas'] += 1
        rel = {'motor': motor, 'origem': origem}
        # 2. transferência: o que já foi aprendido explica estes dados?
        tr = self._testar_biblioteca(motor, dados)
        # transferência direta só com prova forte (explica 100 % de pelo menos 10 exemplos). No estresse, aceitar 90 % fez a
        # biblioteca espalhar fórmulas parecidas porém erradas e o acerto CAIU bloco a bloco (840 -> 762 por mil).
        # Abaixo disso a peça da biblioteca só concorre com a busca nova.
        concorrente = None
        if tr and not (tr[1] >= 0.999 and len(dados) >= 10):
            concorrente, tr = tr, None
        if tr:
            item, acc = tr
            self.exp['contagem']['transferencias'] += 1
            self._guardar_uso(motor, item, origem)
            rel.update({'via': 'biblioteca', 'acerto': round(acc, 4), 'texto': item['texto'], 's': round(time.perf_counter() - t0, 4)})
            self.exp['historico'].append(rel)
            self.exp['historico'] = self.exp['historico'][-5000:]
            return ('biblioteca', item, acc), rel
        # 1. estratégia escolhida + (às vezes) uma rival no mesmo dado
        self.exp['contagem']['buscas'] += 1
        i = self._escolher(motor)
        # "só fica o que sobe": a estratégia padrão (0) sempre concorre, então aprender estratégia nunca deixa pior que o padrão.
        # No 1º estresse de 10 mil, sem isso, o bandido convergia para variações piores e o acerto caía bloco a bloco.
        tentativas = [0] if i == 0 else [0, i]
        if self.rng.random() < self.explorar:
            outros = [j for j in range(len(self.exp['bracos'][motor])) if j != i]
            tentativas.append(self.rng.choice(outros))
        resultados = []
        for j in tentativas:
            h = self._rodar(motor, self.exp['bracos'][motor][j]['config'], dados, semente)
            nota = self._nota(h)
            self._premiar(motor, j, nota)
            resultados.append((nota, j, h))
        nota, j, h = max(resultados, key=lambda z: z[0])
        # controle metacognitivo: se a hipótese não se confirmou, pensa mais (tenta as outras estratégias no mesmo dado)
        if not (h and h.estado == 'validado_holdout'):
            for k in range(len(self.exp['bracos'][motor])):
                if k in tentativas:
                    continue
                h2 = self._rodar(motor, self.exp['bracos'][motor][k]['config'], dados, semente)
                n2 = self._nota(h2)
                self._premiar(motor, k, n2)
                tentativas.append(k)
                if h2 and h2.estado == 'validado_holdout':
                    nota, j, h = n2, k, h2
                    rel['pensou_mais'] = True
                    break
        if concorrente and not (h and h.estado == 'validado_holdout' and nota >= concorrente[1]):
            item, acc = concorrente  # a busca nova não superou a peça da biblioteca
            self.exp['contagem']['transferencias'] += 1
            self._guardar_uso(motor, item, origem)
            rel.update({'via': 'biblioteca_concorrendo', 'acerto': round(acc, 4), 'texto': item['texto'], 's': round(time.perf_counter() - t0, 4)})
            self.exp['historico'].append(rel)
            return ('biblioteca', item, acc), rel
        # 3. autoconhecimento: previu certo?
        n = len(dados)
        conf = self._confianca(h.acerto_treino if h else None, n)
        confirmou = bool(h) and h.estado == 'validado_holdout'
        self._registrar_previsao(conf, confirmou)
        if h and confirmou and n >= 10:  # política de promoção da V28.1: pelo menos 3 casos inéditos confirmando (30 % de 10)
            self._guardar(motor, h, origem)
        estado = h.estado if h else 'sem_hipotese'
        if h and conf < 0.2 and h.estado != 'candidato' and not confirmou:
            estado = 'nao_sei'
            self.exp['contagem']['nao_sei'] += 1
        rel.update({'via': 'busca', 'estrategia': self.exp['bracos'][motor][j]['config'], 'nota_holdout': nota, 'confianca': round(conf, 3),
                    'estado': estado, 's': round(time.perf_counter() - t0, 4)})
        self.exp['historico'].append(rel)
        self.exp['historico'] = self.exp['historico'][-5000:]
        return h, rel

    def _guardar_uso(self, motor, item, origem):
        item['usos'] = item.get('usos', 1) + 1
        item.setdefault('origens', []).append(origem)
        item['origens'] = item['origens'][-20:]

    def resumo(self):
        return {'contagem': self.exp['contagem'], 'calibracao': self.calibracao(),
                'melhor_estrategia': {m: max(bs, key=lambda b: b['soma'] / max(1, b['n']))['config'] for m, bs in self.exp['bracos'].items()},
                'bracos': {m: [{'config': b['config'], 'n': b['n'], 'media': round(b['soma'] / max(1, b['n']), 4)} for b in bs]
                           for m, bs in self.exp['bracos'].items()},
                'biblioteca': {m: len(v) for m, v in self.exp['biblioteca'].items()}}


def _expr_para_json(e):
    return {'op': e.op, 'val': e.val, 'args': [_expr_para_json(a) for a in e.args]}


def _expr_de_json(d):
    return mfo.Expr(d['op'], tuple(_expr_de_json(a) for a in d['args']), d['val'])
