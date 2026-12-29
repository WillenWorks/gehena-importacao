# Instalar o servidor

O servidor inteiro é um projeto do Docker chamado `gehena`, em `/opt/gehena`. Ele não usa nem altera outros contêineres, bancos ou sites da mesma máquina.

| Peça | O que faz | Alcançável de fora | Teto de memória |
|---|---|---|---|
| `mundo` | O jogo | Sim, porta 7777 (TLS) | 512 MB |
| `caddy` | HTTPS da API, com certificado gratuito e automático | Sim, portas 80 e 443 | 128 MB |
| `api` | Contas, personagens e bilhetes | Só pelo proxy | 384 MB |
| `banco` | PostgreSQL 18, só do jogo | Não, nem sai para a internet | 1 GB |
| `copia` | Uma cópia do banco por dia; guarda 14 | Não | 256 MB |

Somados, os tetos dão 2,3 GB. Parado, o conjunto usa perto de 150 MB.

## O que é preciso

- Linux com Docker e o comando `docker compose`, e acesso por chave SSH.
- Um domínio (ou subdomínio) com registro **A** para o IPv4 da máquina, **sem registro AAAA**. O jogo atende só em IPv4, para enxergar o endereço de cada jogador.
- Portas 80, 443 e 7777 (TCP) liberadas no firewall do provedor. O Docker abre portas por fora do `ufw`: quem protege é o firewall do provedor.

Se já houver um proxy nas portas 80 e 443, ele continua lá. Veja "Com outro proxy".

## Primeira vez

No PC, com o Docker aberto e tudo salvo em commit:

```powershell
./infra/publicar.ps1 -Servidor root@MAQUINA -SoEnviar
```

No servidor, uma única vez, e depois o comando que o `publicar.ps1` mostrou:

```sh
cd /opt/gehena
./operar.sh preparar DOMINIO IPV4:7777
./operar.sh atualizar VERSAO
./operar.sh convidar 5
```

As senhas são criadas ali e ficam em `/opt/gehena/.env`. Guarde uma cópia desse arquivo em lugar seguro.

O jogo que usa esse servidor sai assim, e depois pela Unity:

```powershell
./gehena.ps1 preparar-client -Api https://DOMINIO
```

## Atualizar e voltar

`./infra/publicar.ps1 -Servidor root@MAQUINA` envia o commit atual e troca a versão. A ordem é: conferir a versão nova, copiar o banco, migrar, trocar. Se algo falhar, a versão anterior volta sozinha. Quem está jogando cai e pode entrar de novo em alguns segundos, no mesmo lugar.

`./operar.sh voltar` volta à versão anterior sem mexer no banco. Por isso, uma migração nunca pode quebrar a versão anterior: primeiro acrescenta, e só remove numa versão seguinte.

## Cópias

As diárias ficam em `/opt/gehena/copias`, na mesma máquina. Se o disco se perder, elas se perdem junto. Traga para o PC de tempos em tempos:

```powershell
scp root@MAQUINA:/opt/gehena/copias/gehena-*.dump PASTA
```

- `./operar.sh conferir-copia` restaura a mais nova num banco à parte, conta e apaga esse banco. Faça uma vez por mês.
- `./operar.sh restaurar ARQUIVO` troca o banco. O atual fica guardado com outro nome.
- Numa máquina nova: instale normalmente, copie o arquivo para `copias/` e use `restaurar`.

As cópias têm e-mails e senhas embaralhadas (Argon2id). Trate como dado pessoal.

## Com outro proxy

```sh
./operar.sh preparar DOMINIO IPV4:7777 proxy-existente
```

Nesse modo o Caddy do jogo não sobe, e a API atende só em `127.0.0.1:7780`. O proxy da máquina precisa encaminhar `https://DOMINIO/v1/` para lá e **substituir** o cabeçalho `X-Forwarded-For` pelo endereço de quem se conectou. No Nginx:

```nginx
location /v1/ {
    proxy_pass http://127.0.0.1:7780;
    proxy_set_header X-Forwarded-For $remote_addr;
    client_max_body_size 16k;
}
```

Se o proxy da máquina também for um contêiner, ele não alcança `127.0.0.1`: é preciso ligá-lo à rede do jogo, o que muda conforme o caso.

## Medir com robôs

No servidor, `./operar.sh medir 60` abre um mundo separado, sem contas, só para a própria máquina. No PC, com o túnel aberto:

```powershell
scp root@MAQUINA:/opt/gehena/medicao/dev.sha256 .local/medicao.sha256
ssh -N -L 7799:127.0.0.1:7799 root@MAQUINA
dotnet run --project tools/Gehena.Bots -c Release -- --quantos 100 --segundos 40 --porta 7799 --impressao .local/medicao.sha256
```

## Desinstalar

`./operar.sh remover` tira o jogo e guarda os dados. `./operar.sh remover --com-dados` apaga também contas e personagens, depois de confirmar. Nada fora do projeto `gehena` é tocado.
