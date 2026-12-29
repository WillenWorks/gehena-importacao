# Uma imagem só para a API, o mundo e as tarefas de manutenção; o comando escolhe qual roda.
FROM mcr.microsoft.com/dotnet/sdk:10.0 AS build
WORKDIR /src
COPY . .
RUN for p in Api World; do dotnet restore server/Gehena.$p --locked-mode || exit 1; done \
 && dotnet publish server/Gehena.Api -c Release --no-restore -o /saida/api \
 && dotnet publish server/Gehena.World -c Release --no-restore -o /saida/mundo \
 && cp -r content /saida/content && mkdir /vazia

# Sem shell nem gerenciador de pacotes: quem invadir o processo não encontra ferramentas.
FROM mcr.microsoft.com/dotnet/aspnet:10.0-noble-chiseled
WORKDIR /app
COPY --from=build /saida .
# Donos certos para os volumes criados a partir destas pastas.
COPY --from=build --chown=1654:1654 /vazia /chave
COPY --from=build --chown=1654:1654 /vazia /publico
USER 1654
# A porta vem do programa; a que a imagem de base sugere só geraria um aviso.
ENV DOTNET_EnableDiagnostics=0 ASPNETCORE_HTTP_PORTS=
ENTRYPOINT ["dotnet"]
CMD ["mundo/Gehena.World.dll"]
