# oficina

Workflows de execução. Não contém conteúdo: cada execução busca os dados e os passos num repositório privado
e devolve o resultado para lá. Só o dono pode disparar (workflow_dispatch). Sem gatilhos de pull request.

Privacidade: chaves só em Secrets (mascaradas no log); logs só com linhas de resumo; artefatos cifrados e com 1 dia de
retenção; `limpeza.yml` apaga as execuções terminadas há mais de ~20 h (log, artefato e título).
