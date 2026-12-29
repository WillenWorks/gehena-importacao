#!/bin/sh
# Opera o servidor do Gehena nesta máquina. Mexe só no projeto "gehena" do Docker e nesta pasta.
set -eu
cd "$(dirname "$0")"

ajuda() {
    cat <<'FIM'
Uso: ./operar.sh COMANDO

  preparar DOMINIO ENDERECO:PORTA [proxy-existente]
                       cria o .env com senhas novas. ENDERECO é o IPv4 público do mundo
  atualizar VERSAO     copia o banco, migra e troca de versão; se falhar, volta para a anterior
  voltar               volta para a versão anterior (o banco fica como está)
  estado               o que está no ar, memória e cópias
  registros [SERVICO]  últimas linhas: api, mundo, banco, caddy, copia
  convidar N [NOTA]    cria N convites para conta nova
  copiar               faz uma cópia do banco agora
  conferir-copia       restaura a cópia mais nova num banco à parte, confere e apaga esse banco
  restaurar ARQUIVO    troca o banco pelo da cópia; o atual fica guardado com outro nome
  medir SEGUNDOS       abre um mundo à parte, sem contas, só nesta máquina (porta 7799), para os robôs
  parar | iniciar      fecha e abre o jogo
  remover              tira o jogo da máquina. Os dados só saem com "remover --com-dados"
FIM
}

falhar() { echo "ERRO: $*" >&2; exit 1; }
valor() { sed -n "s/^$1=//p" .env; }
gravar() { # troca uma linha do .env sem deixar o arquivo pela metade
    { grep -v "^$1=" .env || true; echo "$1=$2"; } > .env.novo
    chmod 600 .env.novo; mv .env.novo .env
}
senha() { head -c 32 /dev/urandom | od -An -tx1 | tr -d ' \n'; }
dc() {
    if [ "$(valor PROXY)" = existente ]; then docker compose -f compose.yml -f compose.proxy-existente.yml "$@"
    else docker compose --profile caddy "$@"; fi
}
sql() { dc exec -T -e PGOPTIONS=-cclient_min_messages=warning banco psql -X -q -v ON_ERROR_STOP=1 -U postgres -d "${2:-gehena}" -Atc "$1"; }
subir() { dc up -d --wait --wait-timeout 120 --remove-orphans; }

comando="${1:-ajuda}"
[ $# -gt 0 ] && shift
case "$comando" in preparar|ajuda) ;; *) [ -f .env ] || falhar 'falta o .env. Comece por "./operar.sh preparar".' ;; esac

case "$comando" in
preparar)
    [ ! -f .env ] || falhar "já existe um .env aqui; não vou trocar as senhas de um servidor instalado."
    [ $# -ge 2 ] || { ajuda; exit 2; }
    umask 077
    mkdir -p copias
    {
        echo "DOMINIO=$1"; echo "MUNDO_ENDERECO=$2"
        [ "${3:-}" = proxy-existente ] && echo "PROXY=existente" || echo "PROXY=caddy"
        echo "BANCO_SENHA=$(senha)"; echo "API_SENHA=$(senha)"; echo "MUNDO_SENHA=$(senha)"
        echo "CONVITE=sim"
    } > .env
    echo "Pronto. As senhas estão em $(pwd)/.env, que só o administrador lê." ;;

atualizar)
    nova="${1:?diga a versão}"; antiga="$(valor VERSAO)"
    docker image inspect "gehena:$nova" >/dev/null 2>&1 || falhar "a imagem gehena:$nova não está nesta máquina."
    # Uma versão com conteúdo quebrado para aqui, sem tirar ninguém do jogo.
    docker run --rm --network none "gehena:$nova" mundo/Gehena.World.dll validar || falhar "a versão $nova não passou na conferência. Nada mudou."
    gravar VERSAO "$nova"
    if (
        set -e
        dc up -d --wait --wait-timeout 120 banco
        # Na primeira vez ainda não há o que copiar.
        if [ -n "$antiga" ]; then dc run --rm -T copia agora "antes-de-$nova-$(date -u +%Y%m%d-%H%M%S)"; fi
        dc run --rm -T tarefa mundo/Gehena.World.dll migrar
        subir
    ); then
        if [ "$antiga" != "$nova" ]; then gravar VERSAO_ANTERIOR "$antiga"; fi
        echo "No ar: versão $nova."
    else
        dc logs --tail 25 api mundo >&2 || true
        [ -n "$antiga" ] || falhar "a primeira instalação falhou; veja acima."
        gravar VERSAO "$antiga"; subir
        falhar "a versão $nova falhou. Voltei para a $antiga."
    fi ;;

voltar)
    antiga="$(valor VERSAO_ANTERIOR)"; atual="$(valor VERSAO)"
    [ -n "$antiga" ] || falhar "não há versão anterior."
    gravar VERSAO "$antiga"; gravar VERSAO_ANTERIOR "$atual"; subir
    echo "No ar: versão $antiga." ;;

estado)
    echo "Versão $(valor VERSAO), anterior: $(valor VERSAO_ANTERIOR)"
    dc ps --format 'table {{.Service}}\t{{.Status}}'
    docker stats --no-stream --format 'table {{.Name}}\t{{.CPUPerc}}\t{{.MemUsage}}' $(dc ps -q)
    echo "Cópias:"; ls -lh copias | tail -n +2 | tail -5 ;;

registros) dc logs --tail 100 "$@" ;;
convidar) dc run --rm -T tarefa mundo/Gehena.World.dll convidar "${1:-1}" --nota "${2:-}" ;;
copiar) dc run --rm -T copia agora ;;

conferir-copia)
    f="$(ls -t copias/*.dump 2>/dev/null | head -1)"; [ -n "$f" ] || falhar "não há cópia."
    sql "DROP DATABASE IF EXISTS gehena_conferencia WITH (FORCE)" postgres
    sql "CREATE DATABASE gehena_conferencia" postgres
    dc exec -T banco pg_restore -U postgres -d gehena_conferencia --exit-on-error < "$f"
    q="SELECT (SELECT count(*) FROM auth.account) || ' contas, ' || (SELECT count(*) FROM game.character) || ' personagens'"
    echo "$(basename "$f"): $(sql "$q" gehena_conferencia). No ar agora: $(sql "$q")."
    sql "DROP DATABASE gehena_conferencia WITH (FORCE)" postgres ;;

restaurar)
    f="${1:?diga o arquivo}"; [ -f "$f" ] || falhar "não achei $f."
    quando="$(date -u +%Y%m%d_%H%M%S)"
    sql "DROP DATABASE IF EXISTS gehena_novo WITH (FORCE)" postgres
    sql "CREATE DATABASE gehena_novo" postgres
    # Restaura à parte: se a cópia estiver ruim, o jogo nem para.
    dc exec -T banco pg_restore -U postgres -d gehena_novo --exit-on-error < "$f"
    dc stop api mundo copia
    sql "ALTER DATABASE gehena RENAME TO gehena_antes_$quando" postgres
    sql "ALTER DATABASE gehena_novo RENAME TO gehena" postgres
    # A cópia pode ser de uma versão mais antiga do banco.
    dc run --rm -T tarefa mundo/Gehena.World.dll migrar
    subir
    echo "Restaurado. O banco de antes ficou guardado como gehena_antes_$quando." ;;

medir)
    mkdir -p medicao; chown 1654:1654 medicao
    docker run --rm --name gehena-medicao --network host --read-only --cap-drop ALL --memory 512m --cpu-shares 4096 -v "$(pwd)/medicao:/app/.local" \
        "gehena:$(valor VERSAO)" mundo/Gehena.World.dll rodar --dev --porta 7799 --segundos "${1:-60}" ;;

parar) dc stop api mundo caddy copia 2>/dev/null || dc stop api mundo copia; echo "Jogo fechado. O banco continua no ar." ;;
iniciar) subir ;;

remover)
    if [ "${1:-}" = --com-dados ]; then
        printf 'Isto apaga contas e personagens desta máquina. As cópias em %s/copias ficam.\nDigite APAGAR para continuar: ' "$(pwd)"
        read -r certeza; [ "$certeza" = APAGAR ] || falhar "nada foi apagado."
        dc --profile tarefa down --volumes
    else dc --profile tarefa down; echo "Removido. Contas e personagens continuam guardados; \"atualizar\" põe de volta."; fi ;;

ajuda) ajuda ;;
*) ajuda; exit 2 ;;
esac
