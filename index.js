/* Página pública: identifica o sistema operacional, nunca baixa ou executa sem clique. */
(function () {
  'use strict';
  const packages = {
    windows: { label: 'Windows x64', file: 'FabricaReceitas-Setup-Windows-x64.exe' },
    linux: { label: 'Linux', file: 'FabricaReceitas-Setup-Linux.sh' },
    macos: { label: 'macOS', file: 'FabricaReceitas-Setup-macOS.zip' }
  };
  function detect(n) {
    const p = ((n.userAgentData && n.userAgentData.platform) || n.platform || '').toLowerCase();
    const u = (n.userAgent || '').toLowerCase();
    if (/android|iphone|ipad|ipod|cros/.test(u + ' ' + p) || (/mac/.test(p) && n.maxTouchPoints > 1)) return 'unsupported';
    if (/windows|win32|win64/.test(p + ' ' + u)) return 'windows';
    if (/mac|darwin/.test(p + ' ' + u)) return 'macos';
    if (/linux|x11/.test(p + ' ' + u)) return 'linux';
    return 'unknown';
  }
  if (typeof module !== 'undefined') module.exports = { detect, packages };
  if (typeof document === 'undefined') return;
  const english = document.documentElement?.lang === 'en';
  const key = detect(navigator), pkg = packages[key], main = document.getElementById('download-main'), status = document.getElementById('detected');
  if (pkg) {
    main.href = '#instalacao'; main.removeAttribute('download'); main.textContent = (english ? 'Distribution status for ' : 'Estado da distribuição para ') + pkg.label;
    status.textContent = english ? 'Detected platform: ' + pkg.label + '. Downloads blocked until qualification.' : 'Sistema identificado: ' + pkg.label + '. Download bloqueado até homologação.';
  } else {
    status.textContent = english ? (key === 'unsupported' ? 'Desktop application only. Open this page on Windows, Linux or macOS.' : 'Could not identify your system. See the target platforms below.') : (key === 'unsupported' ? 'Este programa é para computador. Abra esta página no Windows, Linux ou macOS.' : 'Não foi possível identificar seu sistema. Consulte as plataformas-alvo abaixo.');
  }
  const motores = english ? [['Example synthesis','Discovers text transformations.'],['Symbolic planning','Searches actions to achieve goals.'],['Counterexamples','Refines competing hypotheses.'],['Demonstrations','Discovers observed variants.'],['Conditions and effects','Learns candidate action models.'],['Conditional recipes','Selects variants according to context.'],['Conformance','Diagnoses sequence deviations.'],['Sub-recipes','Compresses declared procedures.'],['Parametric recipes','Generalizes annotated arguments.'],['Compound guards','Distinguishes false from unknown.'],['Dependency graphs','Organizes declared precedence.'],['Replanning','Finds alternatives to blocked actions.']] : [['Síntese por exemplos','Descobre transformações textuais.'],['Planejamento simbólico','Busca ações para objetivos.'],['Contraexemplos','Refina hipóteses concorrentes.'],['Demonstrações','Descobre variantes observadas.'],['Condições e efeitos','Aprende candidatos a modelos de ações.'],['Receitas condicionais','Escolhe variantes pelo contexto.'],['Conformidade','Diagnostica desvios de sequência.'],['Sub-receitas','Compacta procedimentos declarados.'],['Receitas paramétricas','Generaliza argumentos anotados.'],['Guardas compostas','Diferencia falso de desconhecido.'],['Grafos de dependências','Organiza precedências declaradas.'],['Replanejamento','Procura alternativas a ações bloqueadas.']];
  for (const [name,desc] of motores) {
    const a=document.createElement('article'), h=document.createElement('h3'), p=document.createElement('p');
    a.className='tile'; h.textContent=name; p.textContent=desc; a.append(h,p); document.getElementById('cards').append(a);
  }
}());
