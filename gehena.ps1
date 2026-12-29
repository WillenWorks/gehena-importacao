<#
  Comandos do dia a dia. Exemplos:
    ./gehena.ps1 testar             compila e roda os testes (os de banco pedem GEHENA_TEST_DB)
    ./gehena.ps1 validar            confere content/
    ./gehena.ps1 preparar-client    gera as DLLs, os mapas e o endereço que a Unity usa
    ./gehena.ps1 preparar-client -Api https://DOMINIO    o mesmo, para o jogo que usa o servidor de verdade
    ./gehena.ps1 rodar              banco, contas e mundo, só neste computador (precisa do Docker aberto)
    ./gehena.ps1 rodar -Experiencia 50   o mesmo, subindo de nível 50 vezes mais rápido, para testar as classes
    ./gehena.ps1 rodar-sem-banco    só o mundo, sem contas: para os robôs
    ./gehena.ps1 robos 100 30       100 robôs por 30 segundos contra o "rodar-sem-banco"
#>
param([Parameter(Position = 0)][string]$Comando = 'ajuda', [Parameter(Position = 1)][int]$Quantos = 100, [Parameter(Position = 2)][int]$Segundos = 30, [string]$Api, [int]$Experiencia = 1)
$ErrorActionPreference = 'Stop'
Set-Location $PSScriptRoot

function Invoke-Net { & dotnet @args; if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE } }

switch ($Comando) {
    'testar'  { Invoke-Net build Gehena.slnx -c Release; Invoke-Net test --solution Gehena.slnx -c Release --no-build }
    'validar' { Invoke-Net run --project server/Gehena.World -c Release -- validar }
    'rodar'   {
        if (-not $env:GEHENA_DB) {
            docker compose -f infra/compose.dev.yml up -d --wait
            if ($LASTEXITCODE -ne 0) { Write-Error 'O banco não subiu. O Docker Desktop está aberto?' }
            $env:GEHENA_DB = 'Host=127.0.0.1;Port=5433;Username=postgres;Password=somente-dev;Database=gehena'
        }
        Invoke-Net build Gehena.slnx -c Release
        Invoke-Net artifacts/bin/Gehena.World/release/Gehena.World.dll migrar
        # Os dois dividem esta janela; Ctrl+C encerra ambos.
        $contas = Start-Process dotnet -ArgumentList 'artifacts/bin/Gehena.Api/release/Gehena.Api.dll', 'rodar', '--dev' -NoNewWindow -PassThru
        try { & dotnet artifacts/bin/Gehena.World/release/Gehena.World.dll rodar --dev --banco --experiencia $Experiencia }
        finally { if (-not $contas.WaitForExit(3000)) { Stop-Process -Id $contas.Id } }
    }
    'rodar-sem-banco' { Invoke-Net run --project server/Gehena.World -c Release -- rodar --dev --experiencia $Experiencia }
    'robos'   { Invoke-Net run --project tools/Gehena.Bots -c Release -- --quantos $Quantos --segundos $Segundos }
    'preparar-client' {
        Invoke-Net build shared/Gehena.Protocol/Gehena.Protocol.csproj -c Release
        Invoke-Net build shared/Gehena.Rules/Gehena.Rules.csproj -c Release
        $destino = 'client/Packages/com.willenworks.gehena.shared/Runtime'
        New-Item -ItemType Directory -Force $destino, 'client/Assets/StreamingAssets/mapas' | Out-Null
        # As outras DLLs da lista de dependências já vêm com a Unity.
        $dlls = 'Gehena.Protocol', 'MessagePack', 'MessagePack.Annotations', 'Microsoft.NET.StringTools', 'System.Collections.Immutable', 'System.Runtime.CompilerServices.Unsafe'
        foreach ($d in $dlls) { Copy-Item "artifacts/bin/Gehena.Protocol/release/$d.dll" $destino -Force }
        Copy-Item 'artifacts/bin/Gehena.Rules/release/Gehena.Rules.dll' $destino -Force
        Copy-Item 'content/mapas/*.txt' 'client/Assets/StreamingAssets/mapas' -Force
        # Servidor de verdade: certificado reconhecido pelo Windows, sem impressão. O endereço do mundo vem da API.
        $impressao = ''
        if ($Api) { if ($Api -notmatch '^https://') { Write-Error 'A API só pode ser usada por HTTPS.' } }
        elseif (Test-Path '.local/dev.sha256') { $impressao = (Get-Content '.local/dev.sha256' -Raw).Trim() }
        else { Write-Warning 'Rode "./gehena.ps1 rodar" uma vez para criar o certificado e depois repita este comando.' }
        $json = @{ api = $(if ($Api) { $Api } else { 'https://127.0.0.1:7780' }); fingerprint = $impressao } | ConvertTo-Json
        [IO.File]::WriteAllText((Join-Path $PSScriptRoot 'client/Assets/StreamingAssets/servidor.json'), $json)
        Write-Host 'Client pronto. Abra a pasta client na Unity.'
    }
    default { Get-Content $PSCommandPath -TotalCount 11 -Encoding UTF8 | Select-Object -Skip 1 | Where-Object { $_ -notmatch '#>' } }
}
