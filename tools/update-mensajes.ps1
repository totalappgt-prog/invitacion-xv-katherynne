$ErrorActionPreference = "Stop"

$proj   = "C:\Users\Dany\Documents\Invitacion-Katherynne"
$deploy = Join-Path $proj ".deploy"
$zone   = "b1a87f57cab67993cb085a638bfb0fc6"

# Credenciales locales (tools\secrets.json NO se sube al repo)
$cfg = Get-Content (Join-Path $proj "tools\secrets.json") -Raw | ConvertFrom-Json
$env:CLOUDFLARE_API_TOKEN  = $cfg.cfToken
$env:CLOUDFLARE_ACCOUNT_ID = $cfg.cfAccount

# 1) Descargar todas las confirmaciones -> mensajes-data.json
python "$proj\tools\refresh_mensajes.py"

# 2) Preparar carpeta de despliegue
if (Test-Path $deploy) { Remove-Item $deploy -Recurse -Force }
New-Item -ItemType Directory -Path "$deploy\assets" -Force | Out-Null
Copy-Item "$proj\index.html"         $deploy -Force
Copy-Item "$proj\mensajes.html"      $deploy -Force
Copy-Item "$proj\mensajes-data.json" $deploy -Force
Copy-Item "$proj\_headers"           $deploy -Force
Copy-Item "$proj\assets\music.mp3"   "$deploy\assets\music.mp3" -Force

# 3) Publicar en Cloudflare Pages
wrangler pages deploy $deploy --project-name=xv-yennifer --branch=main --commit-dirty=true | Out-Null

# 4) Invalidar caché de la página y del JSON
$h = @{ Authorization = "Bearer $env:CLOUDFLARE_API_TOKEN"; "User-Agent" = "opencode" }
$body = @{ files = @(
    "https://invitagt.totalappgt.com/mensajes",
    "https://invitagt.totalappgt.com/mensajes-data.json"
) } | ConvertTo-Json -Depth 3
Invoke-RestMethod -Method Post -Uri "https://api.cloudflare.com/client/v4/zones/$zone/purge_cache" -Headers $h -Body $body -ContentType "application/json" | Out-Null

Write-Output "OK mensajes actualizados $(Get-Date -Format 'yyyy-MM-dd HH:mm')"
