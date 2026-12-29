param([string]$GameData='F:/Game/steam/steamapps/common/Hollow Knight/hollow_knight_Data')
$ErrorActionPreference='Stop'
Set-Location (Split-Path -Parent $PSScriptRoot)
$base='dist/HazelKnight-1.0.0-test62'
$stage='dist/HazelKnight-1.0.0-test63'
$plugins='BepInEx/plugins/HazelKnight'
$target="$stage/$plugins"
New-Item -ItemType Directory -Force -Path $target|Out-Null
Copy-Item "$base/$plugins/*" -Destination $target -Force
New-Item -ItemType Directory -Force -Path 'result_show/1.0/story-63'|Out-Null
$out=(Resolve-Path 'result_show/1.0/story-63').Path

$cuts=(Get-Content art/original-vfx/manifest.json -Raw|ConvertFrom-Json).groups|Where-Object {$_.rows.clips.name -contains 'SlashEffect'}
$clips=$cuts.rows.clips|ConvertTo-Json -Depth 12 -Compress
$keys=@($cuts.rows.clips.frames|Where-Object {$_.pixelSize[0] -gt 1}|ForEach-Object {$_.sprite}|Select-Object -Unique)
if($keys.Count -ne 28 -or $cuts.rows.clips.frames.Count -ne 76){throw 'Unexpected frame count'}
$cases=for($i=0;$i -lt $keys.Count;$i++){ 'case "'+$keys[$i]+'": return '+($i+10)+';' }
"namespace HazelKnight { internal static class SlashRule { internal static int Resolve(string name){switch(name){$($cases -join [Environment]::NewLine) default:return -1;}}}}"|Set-Content "$out\SlashRule.cs"
$swords=(Get-Content art/original-vfx/manifest.json -Raw|ConvertFrom-Json).groups.rows.clips|Where-Object name -match '^(NA (Big|Dash) Slash Effect|Cyclone Effect( End)?)$'
$artKeys=@($swords.frames|Where-Object {$_.pixelSize[0] -gt 1}|ForEach-Object {$_.sprite}|Select-Object -Unique)
if($artKeys.Count -ne 19 -or $swords.frames.Count -ne 29){throw 'Unexpected art frames'}
$extra=for($i=0;$i -lt 19;$i++){'case "'+$artKeys[$i]+'": return '+($i+46)+';'}
(Get-Content "$out\SlashRule.cs" -Raw).Replace('default:',($extra -join [Environment]::NewLine)+' default:')|Set-Content "$out\SlashRule.cs"
$g=$GameData
$bep=Join-Path (Split-Path $g) 'BepInEx/core'
$csc=Join-Path $env:WINDIR 'Microsoft.NET/Framework64/v4.0.30319/csc.exe'
& $csc /nologo "/out:$out\CheckSlash50.exe" "$out\SlashRule.cs" src\CheckSlash50.cs
if($LASTEXITCODE){throw 'Slash check compilation failed'}
$rows=$cuts.rows.clips|ForEach-Object {$_.frames.sprite -join ','}
& "$out\CheckSlash50.exe" $rows
if($LASTEXITCODE){throw 'Slash mapping failed'}
& $csc /nologo "/out:$out\CheckArts53.exe" "$out\SlashRule.cs" src\CheckArts53.cs
if($LASTEXITCODE){throw 'Nail art check compilation failed'}
$rows=$swords|ForEach-Object {$_.frames.sprite -join ','}
& "$out\CheckArts53.exe" $rows
if($LASTEXITCODE){throw 'Nail art mapping failed'}
$poses=Get-Content "$base/$plugins/Hazel.tsv"
$frames=@(Import-Csv docs/v1.0/frames.csv |Where-Object library -eq 20600)
$add=foreach($f in $frames |Where-Object {$_.slot -in 164,165,212}){
 $i=[int]$f.frame
 $donor=switch($f.clip){'Dreamer Land'{'Collect Normal 1'} 'Dreamer Lift'{'Collect Magical 3'} 'Look At King'{'Challenge Start'}}
 $d=$frames|Where-Object {$_.clip -eq $donor -and $_.sprite -eq $f.sprite}|Select-Object -First 1
 foreach($prop in 'collectionID','spriteID','boundsXY','uvXY','flip','texture','texelXY'){if(!$d -or $f.$prop -ne $d.$prop){throw "$prop $($f.clip)"}}
 $prefix="$donor|$($d.frame)|"
 $row=@($poses|Where-Object {$_.StartsWith($prefix)})
 if($row.Count -ne 1){throw $prefix}
 $fields=$row[0].Split("`t")
 $fields[0]="$($f.clip)|$i|$($f.sprite)"
 $fields -join "`t"
}
if($add.Count -ne 12){throw 'Missing mappings'}
($poses+$add)|Set-Content "$target/Hazel.tsv" -Encoding utf8NoBOM
foreach($test in 'CheckAll45','CheckRoar62','CheckBench','CheckMagic46'){
 & $csc /nologo "/out:$out/$test.exe" src\FrameRule.cs "src\$test.cs"
 if($LASTEXITCODE){throw $test}
 & "$out/$test.exe" "$target/Hazel.tsv" "$out/$test.tsv"
 if($LASTEXITCODE){throw $test}
}
& $csc /nologo "/out:$out/CheckAcquire47.exe" src\AcquireRule.cs src\CheckAcquire47.cs
if($LASTEXITCODE){throw 'acquire compile'}
& "$out/CheckAcquire47.exe" $target
if($LASTEXITCODE){throw 'acquire'}
$refs=@('mscorlib','System','System.Core','netstandard','UnityEngine','UnityEngine.CoreModule','UnityEngine.ImageConversionModule','UnityEngine.Physics2DModule','UnityEngine.ParticleSystemModule','UnityEngine.VideoModule','TeamCherry.TK2D','TeamCherry.SharedUtils','Assembly-CSharp') | ForEach-Object {"/r:$g/Managed/$_.dll"}
& $csc /nologo /noconfig /nostdlib+ /target:library /define:SHADE42,SHRIEK43,BENCH44,DEATH45,MAGIC46,ACQUIRE47,STAG48,BOLT49,SLASH50,BELL52,EDGE53,EDGE54,INK57,ROAR62,STORY63 /optimize+ "/out:$target/HazelKnight.dll" $refs "/r:$bep/BepInEx.dll" "/r:$bep/0Harmony.dll" src\PreviewV1.cs src\Bolt49.cs src\BellCharge.cs src\BoltRule.cs "$out\SlashRule.cs" src\Rider48.cs src\DeathActors.cs src\MagicActors.cs src\AcquireActors.cs src\AcquireRule.cs src\FrameRule.cs src\QuakeVfx.cs src\ScreamVfx.cs src\DreamArrival.cs src\ArrivalRule.cs
if($LASTEXITCODE){throw 'Compile failed'}

$lines=Get-Content "$base/README.txt" -Encoding utf8
$lines[0].Replace('Test 62','Test 63'),$lines[1],'合并 BepInEx 到游戏根目录。请保留全部 21 个插件文件，包括 NailArts.png。',$lines[3],'补齐升空、落地、望向白王与梦钉获取场景，开放剧情主角替换。影片与贴图不变。仅离线验证。'|Set-Content "$stage/README.txt" -Encoding utf8BOM
$zip="$stage-HK-1.5.12620-win64.zip"
Compress-Archive -Path "$stage/BepInEx","$stage/README.txt" -DestinationPath $zip -Force
$archive=[IO.Compression.ZipFile]::OpenRead((Resolve-Path $zip))
try {
 $files=@($archive.Entries|Where-Object Name)
 if($files.Count -ne 22){throw 'Unexpected package size'}
 foreach($f in $files){
  $stream=$f.Open()
  try{$hash=(Get-FileHash -InputStream $stream).Hash}finally{$stream.Dispose()}
  if($hash -ne (Get-FileHash "$stage/$($f.FullName)").Hash){throw $f.FullName}
  if($f.Name -notin 'README.txt','Hazel.tsv','HazelKnight.dll' -and $hash -ne (Get-FileHash "$base/$($f.FullName)").Hash){throw $f.FullName}
 }
} finally {$archive.Dispose()}
Write-Output $zip









