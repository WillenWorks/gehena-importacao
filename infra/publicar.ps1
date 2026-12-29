<#
  Envia a versão atual para o servidor e a coloca no ar. Exemplo:
    ./infra/publicar.ps1 -Servidor root@meu-servidor
  Na primeira vez, prepare o servidor como está em docs/INSTALACAO.md.
#>
param(
    [Parameter(Mandatory)][string]$Servidor,
    [int]$Porta = 22,
    [string]$Chave,
    [string]$Pasta = '/opt/gehena',
    # Só envia os arquivos; não troca a versão no ar.
    [switch]$SoEnviar
)
$ErrorActionPreference = 'Stop'
Set-Location (Join-Path $PSScriptRoot '..')
if ($Pasta -notmatch '^/[\w./-]+$') { throw 'Pasta inválida.' }

function Invoke-Native([string]$Programa, [string[]]$Opcoes) {
    & $Programa @Opcoes
    if ($LASTEXITCODE -ne 0) { throw "$Programa falhou (código $LASTEXITCODE)." }
}

# A versão no servidor é sempre um commit: dá para saber exatamente o que está no ar.
if (git status --porcelain) { throw 'Há mudanças sem commit. Salve antes de publicar.' }
$versao = (git rev-parse --short=10 HEAD).Trim()
$acesso = @('-o', 'BatchMode=yes'); if ($Chave) { $acesso += '-i', $Chave }
$ssh = $acesso + @('-p', $Porta, $Servidor); $scp = $acesso + @('-q', '-P', $Porta)

New-Item -ItemType Directory -Force .local | Out-Null
$pacote = ".local/gehena-$versao.tar"
Invoke-Native docker @('build', '--platform', 'linux/amd64', '-f', 'infra/Dockerfile', '-t', "gehena:$versao", '.')
Invoke-Native docker @('save', '-o', $pacote, "gehena:$versao")
try {
    Invoke-Native ssh ($ssh + "mkdir -p $Pasta")
    Invoke-Native scp ($scp + @(Get-ChildItem infra/producao -File | ForEach-Object { "infra/producao/$($_.Name)" }) + $pacote + "${Servidor}:$Pasta/")
}
finally { Remove-Item $pacote }
Invoke-Native ssh ($ssh + "cd $Pasta && chmod +x operar.sh && docker load -q -i gehena-$versao.tar && rm gehena-$versao.tar")
if ($SoEnviar) { Write-Host "Enviado. No servidor: cd $Pasta && ./operar.sh atualizar $versao"; exit }
Invoke-Native ssh ($ssh + "cd $Pasta && ./operar.sh atualizar $versao")
