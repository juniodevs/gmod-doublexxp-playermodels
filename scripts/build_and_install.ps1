param(
    [string]$BlenderExe = "D:\Blender\blender.exe",
    [string]$GModDir = "D:\SteamLibrary\steamapps\common\GarrysMod",
    [ValidateSet("all", "juniodevolos", "indy", "vickz", "luis", "rady", "zaigon")]
    [string]$Target = "all",
    [switch]$CompileTextures,
    [switch]$SkipInstall
)

$RepoRoot = Split-Path -Parent $PSScriptRoot
$GModGame = Join-Path $GModDir "garrysmod"
$StudioMdl = Join-Path $GModDir "bin\win64\studiomdl.exe"
$Vtex = Join-Path $GModDir "bin\win64\vtex.exe"
$PackDir = Join-Path $RepoRoot "addon\doublexxp_pm_pack"
$MatOut = Join-Path $PackDir "materials\models\player\doublexxp"
$AddonMdlDir = Join-Path $PackDir "models\player\doublexxp"
New-Item -ItemType Directory -Force -Path $MatOut, $AddonMdlDir | Out-Null

if ($Target -eq "all" -or $Target -eq "juniodevolos") {
    Write-Host "=== Building juniodevolos (Jester) ===" -ForegroundColor Cyan
    & $BlenderExe --background --python (Join-Path $RepoRoot "scripts\build_gmod_model.py")
    if ($LASTEXITCODE -ne 0) { throw "Blender build failed for juniodevolos!" }
}

if ($Target -eq "all" -or $Target -eq "indy") {
    Write-Host "=== Building Indy ===" -ForegroundColor Cyan
    & $BlenderExe --background --python (Join-Path $RepoRoot "scripts\build_indy_model.py")
    if ($LASTEXITCODE -ne 0) { throw "Blender build failed for Indy!" }
}

if ($Target -eq "all" -or $Target -eq "vickz") {
    Write-Host "=== Building Vickz ===" -ForegroundColor Cyan
    & $BlenderExe --background --python (Join-Path $RepoRoot "scripts\build_vickz_model.py")
    if ($LASTEXITCODE -ne 0) { throw "Blender build failed for Vickz!" }
}

if ($Target -eq "all" -or $Target -eq "luis") {
    Write-Host "=== Building Luis ===" -ForegroundColor Cyan
    & $BlenderExe --background --python (Join-Path $RepoRoot "scripts\build_luis_model.py")
    if ($LASTEXITCODE -ne 0) { throw "Blender build failed for Luis!" }
}

if ($Target -eq "all" -or $Target -eq "rady") {
    Write-Host "=== Building Rady ===" -ForegroundColor Cyan
    & $BlenderExe --background --python (Join-Path $RepoRoot "scripts\build_rady_model.py")
    if ($LASTEXITCODE -ne 0) { throw "Blender build failed for Rady!" }
}

if ($Target -eq "all" -or $Target -eq "zaigon") {
    Write-Host "=== Building Zaigon ===" -ForegroundColor Cyan
    & $BlenderExe --background --python (Join-Path $RepoRoot "scripts\build_zaigon_model.py")
    if ($LASTEXITCODE -ne 0) { throw "Blender build failed for Zaigon!" }
}

if ($CompileTextures) {
    Write-Host "=== Compiling VTF textures ===" -ForegroundColor Cyan
    foreach ($tex in @("toon_warp.tga", "outline_black.tga")) {
        & $Vtex -nopause -game $GModGame -outdir $MatOut (Join-Path $RepoRoot "source\textures\$tex")
    }
    if ($Target -eq "all" -or $Target -eq "juniodevolos") {
        & $Vtex -nopause -game $GModGame -outdir $MatOut (Join-Path $RepoRoot "source\textures\jester_diffuse.tga")
        & $Vtex -nopause -game $GModGame -outdir $MatOut (Join-Path $RepoRoot "source\textures\jester_normal.tga")
    }
    if ($Target -eq "all" -or $Target -eq "indy") {
        & $Vtex -nopause -game $GModGame -outdir $MatOut (Join-Path $RepoRoot "source\textures\indy_diffuse.tga")
        & $Vtex -nopause -game $GModGame -outdir $MatOut (Join-Path $RepoRoot "source\textures\indy_normal.tga")
    }
    if ($Target -eq "all" -or $Target -eq "vickz") {
        & $Vtex -nopause -game $GModGame -outdir $MatOut (Join-Path $RepoRoot "source\textures\vickz_diffuse.tga")
        & $Vtex -nopause -game $GModGame -outdir $MatOut (Join-Path $RepoRoot "source\textures\vickz_normal.tga")
    }
    if ($Target -eq "all" -or $Target -eq "luis") {
        & $Vtex -nopause -game $GModGame -outdir $MatOut (Join-Path $RepoRoot "source\textures\luis_diffuse.tga")
        & $Vtex -nopause -game $GModGame -outdir $MatOut (Join-Path $RepoRoot "source\textures\luis_normal.tga")
    }
    if ($Target -eq "all" -or $Target -eq "rady") {
        & $Vtex -nopause -game $GModGame -outdir $MatOut (Join-Path $RepoRoot "source\textures\rady_diffuse.tga")
        & $Vtex -nopause -game $GModGame -outdir $MatOut (Join-Path $RepoRoot "source\textures\rady_normal.tga")
    }
    if ($Target -eq "all" -or $Target -eq "zaigon") {
        & $Vtex -nopause -game $GModGame -outdir $MatOut (Join-Path $RepoRoot "source\textures\zaigon_diffuse.tga")
        & $Vtex -nopause -game $GModGame -outdir $MatOut (Join-Path $RepoRoot "source\textures\zaigon_normal.tga")
    }
}

Write-Host "=== Compiling MDLs with StudioMDL ===" -ForegroundColor Cyan
if ($Target -eq "all" -or $Target -eq "juniodevolos") {
    & $StudioMdl -nop4 -r -game $GModGame (Join-Path $RepoRoot "source\qc\jester.qc")
    if ($LASTEXITCODE -ne 0) { throw "StudioMDL failed on jester.qc!" }
}
if ($Target -eq "all" -or $Target -eq "indy") {
    & $StudioMdl -nop4 -r -game $GModGame (Join-Path $RepoRoot "source\qc\indy.qc")
    if ($LASTEXITCODE -ne 0) { throw "StudioMDL failed on indy.qc!" }
}
if ($Target -eq "all" -or $Target -eq "vickz") {
    & $StudioMdl -nop4 -r -game $GModGame (Join-Path $RepoRoot "source\qc\vickz.qc")
    if ($LASTEXITCODE -ne 0) { throw "StudioMDL failed on vickz.qc!" }
}
if ($Target -eq "all" -or $Target -eq "luis") {
    & $StudioMdl -nop4 -r -game $GModGame (Join-Path $RepoRoot "source\qc\luis.qc")
    if ($LASTEXITCODE -ne 0) { throw "StudioMDL failed on luis.qc!" }
}
if ($Target -eq "all" -or $Target -eq "rady") {
    & $StudioMdl -nop4 -r -game $GModGame (Join-Path $RepoRoot "source\qc\rady.qc")
    if ($LASTEXITCODE -ne 0) { throw "StudioMDL failed on rady.qc!" }
}
if ($Target -eq "all" -or $Target -eq "zaigon") {
    & $StudioMdl -nop4 -r -game $GModGame (Join-Path $RepoRoot "source\qc\zaigon.qc")
    if ($LASTEXITCODE -ne 0) { throw "StudioMDL failed on zaigon.qc!" }
}

$CompiledDir = Join-Path $GModGame "models\player\doublexxp"
if (Test-Path $CompiledDir) {
    Move-Item -Path (Join-Path $CompiledDir "*") -Destination $AddonMdlDir -Force
    Remove-Item -Path $CompiledDir -Force -ErrorAction SilentlyContinue
}

if (-not $SkipInstall) {
    Write-Host "=== Installing DoubleXXP PM Pack into Garry's Mod ===" -ForegroundColor Cyan
    $GModAddon = Join-Path $GModGame "addons\doublexxp_pm_pack"
    if (Test-Path $GModAddon) { Remove-Item -Recurse -Force $GModAddon }
    Copy-Item -Path $PackDir -Destination $GModAddon -Recurse -Force
    Write-Host "Installed to: $GModAddon" -ForegroundColor Green
}

Write-Host "=== DONE ===" -ForegroundColor Green
