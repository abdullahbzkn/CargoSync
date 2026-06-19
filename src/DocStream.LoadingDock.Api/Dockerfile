FROM mcr.microsoft.com/dotnet/sdk:9.0 AS build
WORKDIR /src

COPY DocStream.LoadingDock.sln ./
COPY src/DocStream.LoadingDock.Core/DocStream.LoadingDock.Core.csproj src/DocStream.LoadingDock.Core/
COPY src/DocStream.LoadingDock.Application/DocStream.LoadingDock.Application.csproj src/DocStream.LoadingDock.Application/
COPY src/DocStream.LoadingDock.Infrastructure/DocStream.LoadingDock.Infrastructure.csproj src/DocStream.LoadingDock.Infrastructure/
COPY src/DocStream.LoadingDock.Api/DocStream.LoadingDock.Api.csproj src/DocStream.LoadingDock.Api/

RUN dotnet restore src/DocStream.LoadingDock.Api/DocStream.LoadingDock.Api.csproj

COPY src/ ./src/
RUN dotnet publish src/DocStream.LoadingDock.Api/DocStream.LoadingDock.Api.csproj -c Release -o /app/publish /p:UseAppHost=false

FROM mcr.microsoft.com/dotnet/aspnet:9.0 AS final
WORKDIR /app
RUN apt-get update && apt-get install -y --no-install-recommends curl && rm -rf /var/lib/apt/lists/*
COPY --from=build /app/publish .

ENV ASPNETCORE_URLS=http://+:5095
ENV ASPNETCORE_ENVIRONMENT=Docker

EXPOSE 5095
ENTRYPOINT ["dotnet", "DocStream.LoadingDock.Api.dll"]
