param([string]$Game='F:/Game/steam/steamapps/common/Hollow Knight')
$ErrorActionPreference='Stop'
Set-Location (Split-Path -Parent $PSScriptRoot)
$dir='docs/v1.0/audit62'
$preview='result_show/1.0/audit62'
$data=Join-Path $Game hollow_knight_Data
$live=Join-Path $Game BepInEx/plugins/HazelKnight
$ref='dist/HazelKnight-1.0.0-test62/BepInEx/plugins/HazelKnight'
foreach($f in Get-ChildItem $ref -File){
 if((Get-FileHash $f.FullName).Hash -ne (Get-FileHash "$live/$($f.Name)").Hash){throw "Not Test 62: $($f.Name)"}
}
New-Item -ItemType Directory -Force -Path $dir,$preview|Out-Null
foreach($script in 'scan63','audit_story63','audit_missing63'){
 uv run --offline --no-project --with numpy --with scipy --with pillow --with UnityPy --with typetreegeneratorapi python "src/$script.py" $data
 if($LASTEXITCODE){throw $script}
}
$csc="$env:WINDIR/Microsoft.NET/Framework64/v4.0.30319/csc.exe"
& $csc /nologo "/out:$dir/Probe62.exe" src\Probe62.cs
if($LASTEXITCODE){throw 'Probe compile'}
& "$dir/Probe62.exe" $Game $dir
if($LASTEXITCODE){throw 'DLL probe'}
foreach($n in 'CheckAll45','CheckMagic46','CheckAcquire47','CheckArrival','CheckRoar62','CheckBench'){
 & $csc /nologo "/out:$dir/$n.exe" src\FrameRule.cs src\ArrivalRule.cs src\AcquireRule.cs "src\$n.cs"
 if($LASTEXITCODE){throw $n}
 $target=if($n -eq 'CheckAcquire47'){$live}else{"$live/Hazel.tsv"}
 & "$dir/$n.exe" $target "$dir/$n.tsv"
 if($LASTEXITCODE){throw $n}
}
python src/report63.py $Game
if($LASTEXITCODE){throw 'Report'}
