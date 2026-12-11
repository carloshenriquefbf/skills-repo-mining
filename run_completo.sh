#!/bin/sh
# Coleta completa (sem --pilot). Cada etapa roda em um processo separado.
# Uso (e para retomar apos uma queda, o mesmo comando):
#   nohup caffeinate -i sh run_completo.sh >> run_completo.log 2>&1 &
# So algumas etapas (ex.: na maquina que recebe o resultado do discover):
#   nohup caffeinate -i sh run_completo.sh metadata skills adoption report >> run_completo.log 2>&1 &
# O token vem de GITHUB_TOKEN ou do .env (nunca e escrito no log).
cd "$(dirname "$0")" || exit 1
steps=${*:-"discover metadata skills adoption report"}
for step in $steps; do
  echo "=== $(date '+%Y-%m-%d %H:%M:%S') inicio $step"
  .venv/bin/python -m gm "$step" || {
    rc=$?
    echo "=== $(date '+%Y-%m-%d %H:%M:%S') FALHOU $step (exit $rc)"
    exit "$rc"
  }
  echo "=== $(date '+%Y-%m-%d %H:%M:%S') fim $step"
done
echo "=== $(date '+%Y-%m-%d %H:%M:%S') etapas concluidas: $steps"
