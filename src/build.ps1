param(
    [Parameter(Mandatory)] [string] $GameDirectory,
    [Parameter(Mandatory)] [string] $BepInExDirectory,
    [Parameter(Mandatory)] [string] $Python
)

$ErrorActionPreference = 'Stop'
$root = Split-Path -Parent $PSScriptRoot
$managed = Join-Path $GameDirectory 'hollow_knight_Data/Managed'
$bep = Join-Path $BepInExDirectory 'core/BepInEx.dll'
$version = '0.5.44.1'
$staging = Join-Path $root "dist/HazelKnight-$version"
$payload = Join-Path $staging 'BepInEx/plugins/HazelKnight'
$archive = Join-Path $root "dist/HazelKnight-$version-HK-1.5.12620-win64.zip"
$compiler = Join-Path $env:WINDIR 'Microsoft.NET/Framework64/v4.0.30319/csc.exe'

$references = @('mscorlib', 'System', 'System.Core', 'netstandard', 'UnityEngine',
    'UnityEngine.CoreModule', 'UnityEngine.ImageConversionModule', 'UnityEngine.Physics2DModule', 'UnityEngine.ParticleSystemModule',
    'TeamCherry.TK2D', 'TeamCherry.SharedUtils', 'Assembly-CSharp') | ForEach-Object {
    Join-Path $managed "$_.dll"
}
$references += $bep, (Join-Path $BepInExDirectory 'core/0Harmony.dll')
foreach ($path in $references + $compiler) {
    if (!(Test-Path -LiteralPath $path -PathType Leaf)) { throw "Required file is missing: $path" }
}

New-Item -ItemType Directory -Path $payload -Force | Out-Null
& $Python (Join-Path $PSScriptRoot 'pack_v5.py') $payload
if ($LASTEXITCODE -ne 0) { throw 'Pose atlas packing failed.' }

& $Python (Join-Path $PSScriptRoot 'pack_fireball.py') $payload
if ($LASTEXITCODE -ne 0) { throw 'Fireball atlas packing failed.' }

& $Python (Join-Path $PSScriptRoot 'pack_superdash.py') $payload
if ($LASTEXITCODE -ne 0) { throw 'Super Dash atlas packing failed.' }

& $Python (Join-Path $PSScriptRoot 'pack_scream.py') $payload
if ($LASTEXITCODE -ne 0) { throw 'Scream spell atlas packing failed.' }

& $Python (Join-Path $PSScriptRoot 'pack_quake.py') $payload
if ($LASTEXITCODE -ne 0) { throw 'Dive effects atlas packing failed.' }

& $Python (Join-Path $PSScriptRoot 'pack_acquisition.py') $payload
if ($LASTEXITCODE -ne 0) { throw 'Scene stand-in atlas packing failed.' }

$sourceFiles = @('HazelPlugin.cs', 'PoseSelection.cs', 'FireballVfx.cs', 'SuperDashVfx.cs', 'ScreamVfx.cs', 'QuakeVfx.cs',
    'AcquisitionSkin.cs', 'WingsVfx.cs', 'UnnFocusBubble.cs') | ForEach-Object { Join-Path $PSScriptRoot $_ }
$referenceFlags = $references | ForEach-Object { "/r:$_" }
& $compiler /nologo /noconfig /nostdlib+ /target:library /optimize+ "/out:$payload/HazelKnight.dll" $referenceFlags $sourceFiles
if ($LASTEXITCODE -ne 0) { throw 'Hazel Knight compilation failed.' }

Copy-Item -LiteralPath (Join-Path $root 'README.md') -Destination $staging -Force
Compress-Archive -Path (Join-Path $staging 'BepInEx'), (Join-Path $staging 'README.md') -DestinationPath $archive -Force
Write-Output $archive
