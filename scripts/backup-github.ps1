# Respaldo de Hokma a GitHub. Se corre cada 6 horas con la tarea programada "Hokma-Backup-GitHub".
# - Copia projects\ a _backup-projects\ sin los .git anidados (git no puede guardar repos dentro de repos)
#   y guarda un bundle de cada repo anidado que tenga commits.
# - Sube todo con git add -A, menos claves, bases de datos y archivos de mas de 95 MB.
# - Nunca usa force push.

$ErrorActionPreference = 'Continue'
$root = 'C:\Users\DAVID VIVAS\Hokma'
$log  = Join-Path $root 'scripts\backup-github.log'
Set-Location $root

function Log($m) { "$(Get-Date -Format 'yyyy-MM-dd HH:mm:ss')  $m" | Add-Content -Path $log -Encoding utf8 }

Log 'inicio'

# 1. Proyectos: copia sin .git y bundles de historia
$src = Join-Path $root 'projects'
$dst = Join-Path $root '_backup-projects'
if (Test-Path $src) {
    New-Item -ItemType Directory -Force -Path $dst | Out-Null
    robocopy $src $dst /E /XD .git /NFL /NDL /NJH /NJS /NP | Out-Null
    foreach ($d in Get-ChildItem $src -Directory) {
        if (Test-Path (Join-Path $d.FullName '.git')) {
            git -C $d.FullName rev-parse --verify HEAD *> $null
            if ($LASTEXITCODE -eq 0) {
                git -C $d.FullName bundle create (Join-Path $dst "$($d.Name).bundle") --all *> $null
            }
        }
    }
}

# 2. Preparar cambios
git add -A *> $null

# 3. Guardas: archivos grandes y nombres sensibles quedan fuera
$staged = git diff --cached --name-only
foreach ($f in $staged) {
    $p = Join-Path $root $f
    if (Test-Path -LiteralPath $p -PathType Leaf) {
        $big = (Get-Item -LiteralPath $p).Length -gt 95MB
        $sens = $f -match '(?i)(^|/)\.env|secret|credential|\.pem$|\.key$|settings\.local|\.sqlite|\.db$'
        if ($big -or $sens) {
            git reset -q -- $f *> $null
            Log "omitido: $f"
        }
    }
}

# 4. Commit y push
git diff --cached --quiet
if ($LASTEXITCODE -eq 0) {
    Log 'sin cambios nuevos'
} else {
    git commit -q -m "Respaldo automatico $(Get-Date -Format 'yyyy-MM-dd HH:mm')" *> $null
    if ($LASTEXITCODE -ne 0) { Log 'ERROR en commit'; exit 1 }
}

git push -q origin HEAD:master *> $null
if ($LASTEXITCODE -eq 0) { Log 'push ok' } else { Log "ERROR en push (codigo $LASTEXITCODE)"; exit 1 }
