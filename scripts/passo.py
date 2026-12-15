#!/usr/bin/env python3
"""Extrai o script `run:` de um passo de um workflow (do repositório privado já baixado)
e troca as expressões ${{ ... }} conhecidas pelos valores desta execução.
Uso: passo.py <workflow.yml> <job> <início do nome do passo>  > passo.sh
Expressões aceitas: inputs.pasta, inputs.ramo, github.repository, github.run_id.
Qualquer outra expressão faz o script parar (para não rodar algo pela metade)."""
import os, re, sys, yaml

wf, job, nome = sys.argv[1:4]
d = yaml.safe_load(open(wf))
passos = [s for s in d['jobs'][job]['steps'] if (s.get('name') or '').startswith(nome)]
if len(passos) != 1:
    sys.exit(f'passo "{nome}" não encontrado (ou repetido) em {wf}:{job}')
run = passos[0]['run']
SUB = {
    'inputs.pasta': os.environ.get('SUB_PASTA', ''),
    'inputs.ramo': os.environ.get('SUB_RAMO', ''),
    'github.repository': os.environ['SUB_REPO'],
    'github.run_id': os.environ['GITHUB_RUN_ID'],
}
for v in SUB.values():
    if not re.fullmatch(r'[A-Za-z0-9_./-]*', v):
        sys.exit('valor com caractere não permitido: ' + v)

def troca(m):
    k = m.group(1).strip()
    if k not in SUB:
        sys.exit('expressão desconhecida no passo: ' + k)
    return SUB[k]

sys.stdout.write(re.sub(r'\$\{\{\s*([^}]*?)\s*\}\}', troca, run))
