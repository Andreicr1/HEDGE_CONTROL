# scripts/dev.ps1
# Sobe DB+API via docker-compose e roda frontend em modo dev apontando para o backend

param(
  [string]$ApiPort = "8000",
  [string]$FrontendPort = "3000"
)

$ErrorActionPreference = "Stop"

# raiz do projeto
Set-Location "C:\\Hedge Control"

# subir DB
docker-compose up -d db

# usar host db no container da API
$env:DATABASE_URL = "postgresql+psycopg://postgres:postgres@db:5432/hedge_control"

# recompilar e subir API
docker-compose build api
docker-compose up -d api

# garantir bcrypt correto dentro do container
docker-compose exec api pip install --no-cache-dir "bcrypt==3.2.2"

# aplicar migrações dentro do container
docker-compose exec api sh -c "alembic upgrade head"

# iniciar frontend em nova janela apontando para a API local
Start-Process -NoNewWindow powershell -ArgumentList "-NoExit","-Command", @"
`$env:NEXT_PUBLIC_API_BASE_URL='http://localhost:$ApiPort/api'; cd 'C:\\Hedge Control\\frontend'; npm install; npm run dev -- --port $FrontendPort
"@

Write-Host "API: http://localhost:$ApiPort/api (swagger em /docs)"
Write-Host "Frontend: http://localhost:$FrontendPort"
