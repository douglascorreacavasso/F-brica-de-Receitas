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
  const key = detect(navigator), pkg = packages[key], main = document.getElementById('download-main'), status = document.getElementById('detected');
  if (pkg) {
    main.href = pkg.file; main.setAttribute('download', pkg.file); main.textContent = 'Baixar para ' + pkg.label;
    status.textContent = 'Sistema identificado: ' + pkg.label + '. Confira a opção antes de baixar.';
  } else {
    status.textContent = key === 'unsupported' ? 'Este programa é para computador. Abra esta página no Windows, Linux ou macOS.' : 'Não foi possível identificar seu sistema. Escolha um instalador abaixo.';
  }
  const motores = [['Síntese por exemplos','Descobre transformações textuais.'],['Planejamento simbólico','Busca ações para objetivos.'],['Contraexemplos','Refina hipóteses concorrentes.'],['Demonstrações','Descobre variantes observadas.'],['Condições e efeitos','Aprende candidatos a modelos de ações.'],['Receitas condicionais','Escolhe variantes pelo contexto.'],['Conformidade','Diagnostica desvios de sequência.'],['Sub-receitas','Compacta procedimentos declarados.'],['Receitas paramétricas','Generaliza argumentos anotados.'],['Guardas compostas','Diferencia falso de desconhecido.'],['Grafos de dependências','Organiza precedências declaradas.'],['Replanejamento','Procura alternativas a ações bloqueadas.']];
  for (const [name,desc] of motores) {
    const a=document.createElement('article'), h=document.createElement('h3'), p=document.createElement('p');
    a.className='tile'; h.textContent=name; p.textContent=desc; a.append(h,p); document.getElementById('cards').append(a);
  }
  const m=location.hostname.match(/^([a-z0-9-]+)\.github\.io$/i), slug=location.pathname.split('/').filter(Boolean)[0];
  if (m && slug && !slug.includes('.')) document.getElementById('release-native').href='https://github.com/'+m[1]+'/'+encodeURIComponent(slug)+'/releases';
}());
