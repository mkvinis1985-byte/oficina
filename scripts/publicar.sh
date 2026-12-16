#!/usr/bin/env bash
# Publica o conteúdo de <origem> num ramo do repositório privado. Uso: publicar.sh <ramo> <origem> [subpasta_esparsa]
# Token em $T. Sem saída de git no log (só "publicado"/"falhou").
set -u
B="$1"; O="$2"; SP="${3:-}"; D=$(mktemp -d)
U="https://x-access-token:$T@github.com/mkvinis1985-byte/canais-kit"
if [ -n "$SP" ]; then git clone -q --depth 1 --filter=blob:none --sparse --branch "$B" "$U" "$D" 2>/dev/null && (cd "$D" && git sparse-checkout set --no-cone "/$SP/" 2>/dev/null)
else git clone -q --depth 1 --branch "$B" "$U" "$D" 2>/dev/null; fi || { echo "falhou: clonar o ramo"; exit 1; }
cp -r "$O"/. "$D"/ && cd "$D" && git config user.name midia-bot && git config user.email midia-bot@users.noreply.github.com
git add -A >/dev/null 2>&1; git commit -qm "saida" >/dev/null 2>&1 || { echo "nada novo para publicar"; exit 0; }
for i in 1 2 3 4; do git push -q origin "$B" >/dev/null 2>&1 && { echo "publicado"; exit 0; }; git pull -q --rebase origin "$B" >/dev/null 2>&1; sleep $((i*3)); done
echo "falhou: publicar"; exit 1
