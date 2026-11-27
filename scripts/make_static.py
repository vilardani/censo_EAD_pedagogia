# Gera a versão estática do painel (GitHub Pages) a partir de pagina/index.html e assets/.
import os, re, shutil
P = r'C:\Users\Vilar\Desktop\Microdados\_painel'
OUT = P + r'\repo\docs'
os.makedirs(OUT + r'\data', exist_ok=True)
FILES = {'nacional': 'nacional.csv', 'iesuf': 'ies_uf.csv', 'munof': 'municipios_oferta.csv', 'ies': 'ies.csv',
         'muncoord': 'municipios_coord.csv', 'traj': 'trajetorias_2026.csv', 'mun26': 'municipios_2026.csv',
         'oferta': 'oferta_cursos.csv', 'ofertas': 'ofertas_2026.csv', 'geo': 'uf_geo.json', 'ufmun': 'uf_municipios.csv'}
for f in FILES.values(): shutil.copy(P + r'\assets\\' + f, OUT + r'\data\\' + f)

page = open(P + r'\pagina\index.html', encoding='utf-8').read()
page = re.sub(r'<meta name="dash-[^>]*>\n', '', page)
style = re.search(r'<style>(.*?)</style>', page, re.S).group(1)
body = re.sub(r'<style>.*?</style>', '', page, flags=re.S)
script = re.search(r'<script>(.*)</script>', body, re.S).group(1)
body = re.sub(r'<script>.*</script>', '', body, flags=re.S)

TOKENS = '''
:root{--color-fg:#1d2430;--color-fg-muted:#5b6474;--color-bg:#f6f7f9;--color-panel:#ffffff;--color-border-line:#dde1e7;
--color-ok:#2e7d4f;--color-warn:#b7791f;--color-bad:#b3261e;
--font-anthropic-sans:"Inter",system-ui,-apple-system,"Segoe UI",sans-serif;--font-anthropic-serif:"Source Serif 4",Georgia,serif;
--cds-font-size-caption:12px;--cds-font-size-body:15px;--cds-font-size-heading:17px;--cds-font-size-title:28px;--cds-font-weight-medium:600;
--cds-gap-xs:4px;--cds-gap-sm:8px;--cds-gap-md:12px;--cds-gap-lg:20px;--cds-gap-xl:32px;--cds-pad-xs:4px;--cds-pad-sm:8px;--cds-pad-md:14px;--cds-pad-lg:18px;--cds-pad-xl:28px;--cds-radius:8px;
--cds-chart-muted:#b8bfca;--cds-chart-status-critical:#c8362b;--cds-chart-grid:#e7eaef;--cds-chart-axis:#9aa3b0;--cds-chart-reference:#7d8694;
--cds-text-secondary:#5b6474;--cds-surface-popover:#ffffff;--cds-border:#d3d8df;--cds-shadow-popover:0 4px 14px rgba(20,30,50,.12);
--s1:#2f6db5;--s2:#d9822b;--s3:#2e9a6a;--s4:#8a5cc2;--s5:#6b7a8f}
@media (prefers-color-scheme:dark){:root:not([data-theme="light"]){--color-fg:#e6e9ee;--color-fg-muted:#a3abb8;--color-bg:#14181f;--color-panel:#1c222b;--color-border-line:#2d3540;
--color-ok:#5cc28a;--color-warn:#e0a84a;--color-bad:#f07167;--cds-chart-muted:#5a6473;--cds-chart-status-critical:#f07167;--cds-chart-grid:#28303a;--cds-chart-axis:#6c7685;--cds-chart-reference:#8b95a3;
--cds-text-secondary:#a3abb8;--cds-surface-popover:#222932;--cds-border:#38414d;--cds-shadow-popover:0 4px 14px rgba(0,0,0,.5);
--s1:#6ea2e6;--s2:#f0a35c;--s3:#5cc28a;--s4:#b08ee0;--s5:#93a1b5;color-scheme:dark}}
[hidden]{display:none!important}
body{margin:0;background:var(--color-bg);color:var(--color-fg);font-family:var(--font-anthropic-sans);font-size:15px}
.wrap{max-width:1280px;margin:0 auto;padding-block:24px 48px;padding-left:max(16px,env(safe-area-inset-left,0px));padding-right:max(16px,env(safe-area-inset-right,0px))}
.dash-select{appearance:none;font:inherit;font-size:14px;color:var(--color-fg);background-color:var(--color-panel);border:1px solid var(--color-border-line);border-radius:6px;padding:6px 30px 6px 10px;
background-image:linear-gradient(45deg,transparent 50%,var(--color-fg-muted) 50%),linear-gradient(135deg,var(--color-fg-muted) 50%,transparent 50%);background-position:calc(100% - 15px) 55%,calc(100% - 10px) 55%;background-size:5px 5px;background-repeat:no-repeat;max-width:100%}
.dash-select:focus-visible{outline:2px solid var(--s1);outline-offset:1px}
.dash-skeleton{color:transparent!important;background:var(--color-border-line);border-radius:4px;min-width:3ch;display:inline-block}
.pd-chart.dash-skeleton{display:block}
.foot{margin-top:32px;color:var(--color-fg-muted);font-size:12px}
.foot a{color:inherit}
'''

SHIM = r'''
window.dash = (() => {
  const FILES = %FILES%;
  const store = {}, calcs = {}, draws = [], hooks = []; let ver = 0; let params = %PARAMS%;
  const cache = {};
  const conv = (rows) => rows;
  Object.entries(FILES).forEach(([id, f]) => { store[id] = {status: 'loading', data: []};
    fetch('data/' + f).then((r) => { if (!r.ok) throw new Error(r.status); return f.endsWith('.json') ? r.json() : r.text(); })
      .then((x) => { store[id] = {status: 'ok', data: typeof x === 'string' ? d3.csvParse(x) : x}; ver++; render(); })
      .catch(() => { store[id] = {status: 'error', data: []}; ver++; render(); }); });
  function data(id) {
    if (store[id]) return store[id];
    const c = calcs[id]; if (!c) return {status: 'missing', data: []};
    const key = ver + '|' + JSON.stringify(params);
    if (cache[id] && cache[id].key === key) return cache[id].val;
    const ins = c.inputs.map(data); let val;
    const bad = ins.find((d) => d.status !== 'ok');
    if (bad) val = {status: bad.status, data: null};
    else { try { val = {status: 'ok', data: c.fn(...ins.map((d) => d.data))}; } catch (e) { console.error(id, e); val = {status: 'error', data: null}; } }
    cache[id] = {key, val}; return val;
  }
  function render() {
    hooks.forEach((fn) => { try { fn(); } catch (e) { console.error(e); } });
    draws.forEach(([name, fn]) => document.querySelectorAll('[data-draw="' + name + '"]').forEach((el) => {
      if (el.closest('[hidden]')) return; try { fn(el); } catch (e) { console.error(name, e); } }));
  }
  let rt; window.addEventListener('resize', () => { clearTimeout(rt); rt = setTimeout(render, 150); });
  return {
    colors: ['var(--s1)', 'var(--s2)', 'var(--s3)', 'var(--s4)', 'var(--s5)'],
    data, calc: (id, c) => { calcs[id] = c; }, loader: () => {},
    draw: (name, fn) => { if (fn) draws.push([name, typeof fn === 'function' ? fn : (el) => fn.update(el, fn.mount && fn.mount(el))]); else render(); },
    onData: (fn) => { hooks.push(fn); }, params: () => Object.assign({}, params),
    setParams: (o) => { params = Object.assign({}, params, o); render(); }, resetParams: () => { params = %PARAMS%; render(); },
    setLink: (id) => { try { history.replaceState(null, '', '#' + id); } catch (e) {} render(); }, refresh: () => {},
    _render: render
  };
})();
'''
import json
PARAMS = {"ano": 2025, "local": "", "rede": "", "modmap": "0", "metric": "mat", "camada": "uf", "modg": "2", "tipo": "", "semiini": "ini"}
SHIM = SHIM.replace('%FILES%', json.dumps(FILES)).replace('%PARAMS%', json.dumps(PARAMS))

html = f'''<!doctype html>
<html lang="pt-BR">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>Painel Pedagogia 2009–2026</title>
<meta name="description" content="Evolução da Pedagogia presencial, EaD e semipresencial (Censo INEP 2009–2025) e cenário pós-Decreto 12.456/2025 (e-MEC ago/2026).">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Inter:wght@400;600&family=Source+Serif+4:wght@400&display=swap">
<style>{TOKENS}{style}</style>
<script src="https://cdnjs.cloudflare.com/ajax/libs/d3/7.8.5/d3.min.js"></script>
</head>
<body>
<div class="wrap">
{body.strip()}
<p class="foot">Painel estático gerado a partir dos microdados do Censo da Educação Superior (INEP) e do cadastro e-MEC. Código e método: <a href="https://github.com/vilardani/censo_EAD_pedagogia">github.com/vilardani/censo_EAD_pedagogia</a>.</p>
</div>
<script>{SHIM}</script>
<script>{script}
dash._render();
</script>
</body>
</html>
'''
open(OUT + r'\index.html', 'w', encoding='utf-8').write(html)
print('ok', len(html))
