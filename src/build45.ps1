param([string]$GameData,[string]$Python)
$ErrorActionPreference='Stop'
Set-Location (Split-Path -Parent $PSScriptRoot)
$g=$GameData
$bep=Join-Path (Split-Path $g) 'BepInEx/core'
$csc=Join-Path $env:WINDIR 'Microsoft.NET/Framework64/v4.0.30319/csc.exe'
$target='dist/HazelKnight-1.0.0-test45/BepInEx/plugins/HazelKnight'
New-Item -ItemType Directory -Force -Path $target | Out-Null
$refs=@('mscorlib','System','System.Core','netstandard','UnityEngine','UnityEngine.CoreModule','UnityEngine.ImageConversionModule','UnityEngine.Physics2DModule','UnityEngine.ParticleSystemModule','TeamCherry.TK2D','TeamCherry.SharedUtils','Assembly-CSharp') | ForEach-Object {"/r:$g/Managed/$_.dll"}
& $csc /nologo /noconfig /nostdlib+ /target:library /define:SHADE42,SHRIEK43,BENCH44,DEATH45 /optimize+ "/out:$target/HazelKnight.dll" $refs "/r:$bep/BepInEx.dll" "/r:$bep/0Harmony.dll" src\PreviewV1.cs src\DeathActors.cs src\FrameRule.cs src\QuakeVfx.cs src\ScreamVfx.cs src\DreamArrival.cs src\ArrivalRule.cs
if($LASTEXITCODE){throw 'Compile failed'}

$review='result_show\1.0\death-45'
New-Item -ItemType Directory -Force -Path $review | Out-Null
& $csc /nologo "/out:$review\CheckArrival.exe" src\ArrivalRule.cs src\CheckArrival.cs
if($LASTEXITCODE){throw 'Rule check compilation failed'}
& "$review\CheckArrival.exe"
if($LASTEXITCODE){throw 'Rule check failed'}

& $csc /nologo "/out:$review\CheckBench.exe" src\FrameRule.cs src\CheckBench.cs
if($LASTEXITCODE){throw 'Bench test compilation failed'}
& $Python -S src\death45_v1.py $g
if($LASTEXITCODE){throw 'Pack failed'}
& "$review\CheckBench.exe" 'dist\HazelKnight-1.0.0-test45\BepInEx\plugins\HazelKnight\Hazel.tsv' "$review\held.tsv"
if($LASTEXITCODE){throw 'Bench check failed'}

& $csc /nologo "/out:$review\CheckAll45.exe" src\FrameRule.cs src\CheckAll45.cs
if($LASTEXITCODE){throw 'Audit compile failed'}
& "$review\CheckAll45.exe" "$target/Hazel.tsv" "$review\audit.tsv"
if($LASTEXITCODE){throw 'Audit failed'}
