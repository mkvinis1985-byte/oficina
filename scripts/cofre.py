#!/usr/bin/env python3
"""Imprime `export NOME=valor` para as chaves pedidas, lidas do segredo único (JSON em $KS). Uso: eval "$(python3 cofre.py A B)"."""
import json, os, shlex, sys
s = json.loads(os.environ.get('KS') or '{}')
for k in sys.argv[1:]:
    if s.get(k):
        print('export %s=%s' % (k, shlex.quote(s[k])))
