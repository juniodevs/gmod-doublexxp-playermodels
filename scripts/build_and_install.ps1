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
$AddonNpcDir = Join-Path $PackDir "models\npc\doublexxp"
New-Item -ItemType Directory -Force -Path $MatOut, $AddonMdlDir, $AddonNpcDir | Out-Null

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
$QcMap = @(
    @("juniodevolos", "jester"),
    @("indy",         "indy"),
    @("vickz",        "vickz"),
    @("luis",         "luis"),
    @("rady",         "rady"),
    @("zaigon",       "zaigon")
)
foreach ($entry in $QcMap) {
    $tName = $entry[0]
    $stem  = $entry[1]
    if ($Target -eq "all" -or $Target -eq $tName) {
        foreach ($qcFile in @("$stem.qc", "${stem}_npc_ally.qc", "${stem}_npc_hostile.qc")) {
            $qcFull = Join-Path $RepoRoot "source\qc\$qcFile"
            if (Test-Path $qcFull) {
                & $StudioMdl -nop4 -r -game $GModGame $qcFull
                if ($LASTEXITCODE -ne 0) { throw "StudioMDL failed on $qcFile!" }
            }
        }
    }
}

$CompiledDir = Join-Path $GModGame "models\player\doublexxp"
if (Test-Path $CompiledDir) {
    Move-Item -Path (Join-Path $CompiledDir "*") -Destination $AddonMdlDir -Force
    Remove-Item -Path $CompiledDir -Force -ErrorAction SilentlyContinue
}

$CompiledNpcDir = Join-Path $GModGame "models\npc\doublexxp"
if (Test-Path $CompiledNpcDir) {
    Move-Item -Path (Join-Path $CompiledNpcDir "*") -Destination $AddonNpcDir -Force
    Remove-Item -Path $CompiledNpcDir -Force -ErrorAction SilentlyContinue
    Remove-Item -Path (Join-Path $GModGame "models\npc") -Force -ErrorAction SilentlyContinue
}

if (-not $SkipInstall) {
    Write-Host "=== Installing DoubleXXP PM Pack into Garry's Mod ===" -ForegroundColor Cyan
    $GModAddon = Join-Path $GModGame "addons\doublexxp_pm_pack"
    New-Item -ItemType Directory -Force -Path $GModAddon | Out-Null
    Copy-Item -Path (Join-Path $PackDir "*") -Destination $GModAddon -Recurse -Force
    Write-Host "Installed to: $GModAddon" -ForegroundColor Green
}

Write-Host "=== DONE ===" -ForegroundColor Green
