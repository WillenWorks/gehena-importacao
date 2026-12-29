#!/bin/sh
# Roda dentro do contêiner "copia". "copiar.sh agora [nome]" faz uma e termina; sem nada, faz uma por dia.
set -eu
umask 077

copiar() {
    f="/copias/$1.dump"
    pg_dump -Fc -d gehena -f "$f.parcial"
    # Só vira cópia depois de dar para ler inteira.
    pg_restore -f /dev/null "$f.parcial"
    mv "$f.parcial" "$f"
    echo "Cópia pronta: $(basename "$f")"
}

if [ "${1:-}" = agora ]; then copiar "${2:-manual-$(date -u +%Y%m%d-%H%M%S)}"; exit; fi

trap 'exit 0' TERM INT
while true; do
    hoje="gehena-$(date -u +%Y%m%d)"
    if [ ! -f "/copias/$hoje.dump" ] && copiar "$hoje"; then
        # As diárias mais antigas saem; as manuais e as de antes de atualizar ficam até alguém apagar.
        ls -1 /copias/gehena-*.dump | sort -r | tail -n "+$((COPIAS_GUARDADAS + 1))" | xargs -r rm --
    fi
    sleep 900 & wait $!
done
