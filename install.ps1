<#
.SYNOPSIS
    Instalador automático de Academic Writer Hub y sus 13 skills activas + repos opcionales (incl. Google PaperOrchestra).
.DESCRIPTION
    1. Instala academic-writer-hub en %USERPROFILE%\.gemini\config\skills\academic-writer-hub
    2. Instala las 6 skills personalizadas incluidas en bundled-skills\
    3. Descarga automáticamente las 7 skills públicas upstream vía `npx skills add`
    4. Pregunta interactivamente qué repositorios opcionales clonar (Google PaperOrchestra, TinyStyler, StyleGuard, NeuroWriter)
#>
param(
    [switch]$Force,
    [switch]$SkipUpstream,
    [switch]$SkipOptional,
    [switch]$IncludePaperOrchestra,
    [switch]$IncludeAllRepos,
    [string]$ExternalToolsDir = ""
)

$ErrorActionPreference = "Stop"
$RepoRoot = Split-Path -Parent $MyInvocation.MyCommand.Path
$SkillsRoot = Join-Path $env:USERPROFILE ".gemini\config\skills"
$AgentsSkillsRoot = Join-Path $env:USERPROFILE ".agents\skills"
$DepsFile = Join-Path $RepoRoot "dependencies.json"

if (-not (Test-Path $DepsFile)) {
    Write-Error "No se encontró dependencies.json en $RepoRoot"
    exit 1
}

$Deps = Get-Content $DepsFile -Raw -Encoding UTF8 | ConvertFrom-Json
New-Item -ItemType Directory -Force -Path $SkillsRoot | Out-Null

Write-Host "=================================================================" -ForegroundColor Cyan
Write-Host "  Academic Writer Hub - Instalador Automático de Skills y Tools" -ForegroundColor Cyan
Write-Host "=================================================================" -ForegroundColor Cyan
Write-Host "Destino global de skills: $SkillsRoot`n"

# 1. Instalar la hub principal
$HubTarget = Join-Path $SkillsRoot "academic-writer-hub"
New-Item -ItemType Directory -Force -Path $HubTarget | Out-Null
Copy-Item -Path (Join-Path $RepoRoot "SKILL.md") -Destination $HubTarget -Force
Copy-Item -Path (Join-Path $RepoRoot "references") -Destination $HubTarget -Recurse -Force
Write-Host "[OK] 1/4 Skill principal 'academic-writer-hub' instalada." -ForegroundColor Green

# 2. Instalar las 6 skills personalizadas incluidas en bundled-skills/
Write-Host "`n[2/4] Instalando las 6 skills personalizadas incluidas..." -ForegroundColor Yellow
foreach ($skill in $Deps.bundled_skills) {
    $srcDir = Join-Path $RepoRoot $skill.path
    $dstDir = Join-Path $SkillsRoot $skill.name
    if ((Test-Path $dstDir) -and (-not $Force)) {
        Write-Host "  [SKIP] $($skill.name) ya existe (usa -Force para sobrescribir)." -ForegroundColor DarkGray
    } else {
        if (Test-Path $dstDir) { Remove-Item -Recurse -Force $dstDir }
        Copy-Item -Path $srcDir -Destination $dstDir -Recurse -Force
        Write-Host "  [OK]   $($skill.name) instalada." -ForegroundColor Green
    }
}

# 3. Descargar automáticamente las 7 skills públicas upstream vía npx skills
Write-Host "`n[3/4] Instalando las 7 skills públicas upstream..." -ForegroundColor Yellow
if ($SkipUpstream) {
    Write-Host "  [SKIP] Omitido por bandera -SkipUpstream." -ForegroundColor DarkGray
} else {
    $npxCmd = Get-Command npx -ErrorAction SilentlyContinue
    if (-not $npxCmd) {
        Write-Warning "Node.js / npx no está instalado en PATH. Instala Node.js 18+ y vuelve a ejecutar install.ps1 para descargar las 7 skills upstream."
    } else {
        foreach ($up in $Deps.upstream_skills) {
            $dstDir = Join-Path $SkillsRoot $up.name
            if ((Test-Path $dstDir) -and (-not $Force)) {
                Write-Host "  [SKIP] $($up.name) ya instalada en $dstDir." -ForegroundColor DarkGray
                continue
            }
            Write-Host "  [GET]  Descargando $($up.name) desde $($up.package)..." -ForegroundColor Cyan
            try {
                & npx --yes skills add $up.package --skill $up.skill -g -y
                # Sincronizar si skills CLI la instaló en ~/.agents/skills/ en lugar de ~/.gemini/config/skills/
                $agentAlt = Join-Path $AgentsSkillsRoot $up.name
                if ((-not (Test-Path $dstDir)) -and (Test-Path $agentAlt)) {
                    Copy-Item -Path $agentAlt -Destination $dstDir -Recurse -Force
                }
                if (Test-Path $dstDir) {
                    Write-Host "  [OK]   $($up.name) lista." -ForegroundColor Green
                } else {
                    Write-Warning "  [WARN] Revisa manualmente la ubicación de $($up.name) instalada por npx skills."
                }
            } catch {
                Write-Warning "  [ERR]  No se pudo instalar $($up.name): $($_.Exception.Message)"
            }
        }
    }
}

# 4. Pregunta interactiva: repositorios externos (Google PaperOrchestra, TinyStyler, StyleGuard, NeuroWriter) + pesos Real-ESRGAN
Write-Host "`n[4/4] Componentes opcionales y repositorios externos" -ForegroundColor Yellow
if ([string]::IsNullOrWhiteSpace($ExternalToolsDir)) {
    $ExternalToolsDir = Join-Path $RepoRoot "external_tools"
}

$reposToClone = @()
if ($IncludeAllRepos) {
    $reposToClone = $Deps.optional_external_repos
} elseif ($IncludePaperOrchestra) {
    $reposToClone = $Deps.optional_external_repos | Where-Object { $_.id -eq "paper-orchestra" }
} elseif (-not $SkipOptional) {
    Write-Host ""
    Write-Host "¿Qué repositorios externos de redacción/orquestación deseas clonar en '$ExternalToolsDir'?" -ForegroundColor White
    Write-Host "  [P] Solo Google PaperOrchestra (pipeline oficial multi-agente en LaTeX)"
    Write-Host "  [A] Todos (PaperOrchestra + TinyStyler + StyleGuard + NeuroWriter)"
    Write-Host "  [N] Ninguno por ahora (el Modo PaperOrchestra nativo funciona sin clonar nada extra)"
    $choice = Read-Host "Elige una opción [P/A/N] (por defecto: N)"
    switch ($choice.Trim().ToUpper()) {
        "P" { $reposToClone = $Deps.optional_external_repos | Where-Object { $_.id -eq "paper-orchestra" } }
        "A" { $reposToClone = $Deps.optional_external_repos }
        default { Write-Host "  [SKIP] Sin repositorios externos adicionales." -ForegroundColor DarkGray }
    }

    # Pregunta opcional por pesos Real-ESRGAN para document-enhancer
    $deWeights = Join-Path $SkillsRoot "document-enhancer\scripts\RealESRGAN_x4plus.pth"
    if (-not (Test-Path $deWeights)) {
        $dlWeights = Read-Host "¿Descargar pesos Real-ESRGAN (~64 MB) para super-resolución 4x en document-enhancer? [s/N]"
        if ($dlWeights.Trim().ToUpper() -eq "S") {
            $deMeta = $Deps.bundled_skills | Where-Object { $_.name -eq "document-enhancer" }
            Write-Host "  [GET] Descargando RealESRGAN_x4plus.pth..." -ForegroundColor Cyan
            Invoke-WebRequest -Uri $deMeta.optional_weights_url -OutFile $deWeights
            Write-Host "  [OK]  Pesos guardados en $deWeights" -ForegroundColor Green
        }
    }
}

if ($reposToClone.Count -gt 0) {
    $gitCmd = Get-Command git -ErrorAction SilentlyContinue
    if (-not $gitCmd) {
        Write-Warning "Git no encontrado en PATH; no se pudieron clonar los repositorios opcionales."
    } else {
        New-Item -ItemType Directory -Force -Path $ExternalToolsDir | Out-Null
        foreach ($repo in $reposToClone) {
            $targetRepoDir = Join-Path $ExternalToolsDir $repo.id
            if (Test-Path $targetRepoDir) {
                Write-Host "  [SKIP] $($repo.name) ya existe en $targetRepoDir" -ForegroundColor DarkGray
            } else {
                Write-Host "  [GIT]  Clonando $($repo.name) ($($repo.repo))..." -ForegroundColor Cyan
                & git clone --depth 1 $repo.repo $targetRepoDir
                Write-Host "  [OK]   $($repo.name) clonado en $targetRepoDir" -ForegroundColor Green
            }
        }
    }
}

Write-Host "`n=================================================================" -ForegroundColor Green
Write-Host "  Instalación completada. Reinicia o abre una nueva sesión en" -ForegroundColor Green
Write-Host "  Antigravity para que 'academic-writer-hub' se cargue." -ForegroundColor Green
Write-Host "=================================================================" -ForegroundColor Green
