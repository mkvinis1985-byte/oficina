#!/usr/bin/env python3
"""Lê o pedido desta execução e devolve os valores como saídas do passo, MASCARADOS no log.
Com inputs.id: o pedido (JSON) vem do repositório privado (ramo de pedidos, arquivo p/<id>.json), assim nenhum
caminho, nome de pasta ou texto aparece no título, nos inputs nem no log desta execução pública.
Sem id (forma antiga): usa os inputs recebidos (também mascarados daqui para a frente).
Env: ID, PRIV (dono/repo privado), T (token, só leitura do pedido), RAMO_PED, DEF_* (padrões), IN_* (inputs antigos)."""
import base64, json, os, re, sys, urllib.request

CAMPOS = ['pasta', 'ramo', 'arquivo', 'modelo', 'idioma', 'langs', 'tema', 'chave', 'nome', 'urls', 'ua',
          'termos', 'consultas', 'canais', 'depois', 'regiao', 'ordem', 'max', 'ids', 'vid', 'altura', 'partes']
# texto livre (buscas): só vai em variáveis de ambiente, nunca em código; mascarado inteiro e por partes
TEXTO = ('termos', 'consultas', 'canais', 'ids')
OK = {'tema': r'[A-Za-z0-9 ,.()\-]*', 'arquivo': r'[A-Za-z0-9_./;\- \n]*',
      'urls': r"[A-Za-z0-9:/?&=%._~+#,;@!$*()\-\s]*", 'ua': r'[A-Za-z0-9 ./;:,()_\-]*',
      'depois': r'[0-9TZ:\-]*', 'regiao': r'[A-Z]{0,2}', 'ordem': r'[a-zA-Z]*', 'max': r'[0-9]*', 'altura': r'[0-9]*', 'partes': r'(sim|nao)?',
      'vid': r'[A-Za-z0-9_\-]*'}
for _c in TEXTO:
    OK[_c] = r"[\w \-.,;:|'&()/@#+!?\"]*"
pid = os.environ.get('ID', '').strip()
if pid:
    if not re.fullmatch(r'[a-f0-9]{8,32}', pid):
        sys.exit('::error::id inválido')
    u = f"https://api.github.com/repos/{os.environ['PRIV']}/contents/p/{pid}.json?ref={os.environ.get('RAMO_PED', 'oficina-pedidos')}"
    r = urllib.request.Request(u, headers={'Authorization': 'Bearer ' + os.environ['T'], 'Accept': 'application/vnd.github+json'})
    try:
        ped = json.loads(base64.b64decode(json.load(urllib.request.urlopen(r, timeout=30))['content']))
    except Exception as e:
        sys.exit('::error::pedido não encontrado (' + type(e).__name__ + ')')
else:
    ped = {c: os.environ.get('IN_' + c.upper(), '') for c in CAMPOS}
v = {c: str(ped.get(c) or os.environ.get('DEF_' + c.upper(), '')).strip() for c in CAMPOS}
for c in [x for x in os.environ.get('REQ', '').split(',') if x]:
    if not v.get(c):
        sys.exit(f'::error::falta {c} no pedido')
for c, x in v.items():
    if '\n' in x and c not in ('arquivo', 'urls', 'ids') or not re.fullmatch(OK.get(c, r'[A-Za-z0-9_.,/\-]*'), x) or ('..' in x and c not in ('urls',) + TEXTO):
        sys.exit(f'::error::valor inválido em {c}')
# máscara: valor inteiro + começo dos caminhos (ex.: "xx" e "xx/yy" de "xx/yy/zz")
masc = set()
for c, x in v.items():
    if not x or c in ('modelo', 'idioma', 'langs', 'chave', 'ua', 'depois', 'regiao', 'ordem', 'max', 'altura', 'partes'):
        continue
    partes = re.split(r'[;\s]+', x) if c in ('arquivo', 'urls', 'ids') else ([x] + re.split(r'\s*[;|]\s*', x)) if c in TEXTO else [x]
    for linha in partes:
        if not linha:
            continue
        masc.add(linha)
        if c not in ('tema', 'urls') + TEXTO:
            seg = linha.strip('/').split('/')
            for k in (1, 2):
                if len(seg) > k:
                    masc.add('/'.join(seg[:k]))
for m in sorted(masc, key=len, reverse=True):
    if len(m) >= 2:
        print('::add-mask::' + m)
v['lista'] = '\n'.join(l for l in re.split(r'[;\s]+', v['arquivo']) if l)
with open(os.environ['GITHUB_OUTPUT'], 'a') as f:
    for c, x in v.items():
        f.write(f'{c}<<FIM_{pid or "x"}\n{x}\nFIM_{pid or "x"}\n')
print('pedido lido' + (' (id)' if pid else ' (inputs)'))
