param([string]$GameData='F:/Game/steam/steamapps/common/Hollow Knight/hollow_knight_Data')
$ErrorActionPreference='Stop'
Set-Location (Split-Path -Parent $PSScriptRoot)
$base='dist/HazelKnight-1.0.0-test48'
$stage='dist/HazelKnight-1.0.0-test49'
$plugins='BepInEx/plugins/HazelKnight'
$target="$stage/$plugins"
New-Item -ItemType Directory -Force -Path $target|Out-Null
Copy-Item "$base/$plugins/*" -Exclude '*.dll' -Destination $target -Force
$out=(Resolve-Path 'result_show/1.0/bolt-study-49').Path
$clips=((Get-Content art/original-vfx/manifest.json -Raw|ConvertFrom-Json).groups[0].rows[1].clips|ConvertTo-Json -Depth 15 -Compress)
$chrome='C:/Program Files/Google/Chrome/Application/chrome.exe'
$profile=Join-Path $env:TEMP ('bolt-'+[guid]::NewGuid())
$js=Get-Content src/bolt49.js -Raw
"<body><script>$js
pack($clips).catch(e=>document.body.textContent=e.stack)</script>"|Set-Content "$out/pack.html" -Encoding utf8
$html=& $chrome --headless --disable-gpu --allow-file-access-from-files "--user-data-dir=$profile" --no-first-run --virtual-time-budget=5000 --dump-dom ([uri]"$out/pack.html").AbsoluteUri 2>$null | Out-String
if(($html -join '') -notmatch '<body>data:image/png;base64,([^<]+)</body>'){throw ($html|Select-Object -Last 3|Out-String)}
[IO.File]::WriteAllBytes((Join-Path (Resolve-Path $target).Path 'CherryBolt.png'),[Convert]::FromBase64String($Matches[1]))
$g=$GameData
$packed=[Convert]::ToBase64String([IO.File]::ReadAllBytes((Resolve-Path "$target/CherryBolt.png")))
(Get-Content src/review49.html -Raw).Replace('DATA',$clips).Replace('PACKED',"data:image/png;base64,$packed")|Set-Content "$out/test49.html" -Encoding utf8
$bep=Join-Path (Split-Path $g) 'BepInEx/core'
$csc=Join-Path $env:WINDIR 'Microsoft.NET/Framework64/v4.0.30319/csc.exe'
& $csc /nologo "/out:$out/CheckBolt49.exe" src\BoltRule.cs src\CheckBolt49.cs
if($LASTEXITCODE){throw 'Rule compile failed'}
$rows=($clips|ConvertFrom-Json).frames|ForEach-Object {$_.collection+'|'+$_.sprite}
& "$out/CheckBolt49.exe" $rows
if($LASTEXITCODE){throw 'Frame mapping failed'}
$refs=@('mscorlib','System','System.Core','netstandard','UnityEngine','UnityEngine.CoreModule','UnityEngine.ImageConversionModule','UnityEngine.Physics2DModule','UnityEngine.ParticleSystemModule','UnityEngine.VideoModule','TeamCherry.TK2D','TeamCherry.SharedUtils','Assembly-CSharp') | ForEach-Object {"/r:$g/Managed/$_.dll"}
& $csc /nologo /noconfig /nostdlib+ /target:library /define:SHADE42,SHRIEK43,BENCH44,DEATH45,MAGIC46,ACQUIRE47,STAG48,BOLT49 /optimize+ "/out:$target/HazelKnight.dll" $refs "/r:$bep/BepInEx.dll" "/r:$bep/0Harmony.dll" src\PreviewV1.cs src\Bolt49.cs src\BoltRule.cs src\Rider48.cs src\DeathActors.cs src\MagicActors.cs src\AcquireActors.cs src\AcquireRule.cs src\FrameRule.cs src\QuakeVfx.cs src\ScreamVfx.cs src\DreamArrival.cs src\ArrivalRule.cs
if($LASTEXITCODE){throw 'Compile failed'}
if($LASTEXITCODE){throw 'Audit compile failed'}
if($LASTEXITCODE){throw 'Magic check compile failed'}
if($LASTEXITCODE){throw 'Acquisition rule compile failed'}

$lines=Get-Content "$base/README.txt" -Encoding utf8
$lines[0].Replace('Test 48','Test 49'),$lines[1],'合并 BepInEx 到游戏根目录。请保留全部 17 个插件文件，包括 CherryBolt.png。',$lines[3],'白波与黑波飞行段使用短柄奶油樱桃绿冻，保留原版施法、命中与消散。仅离线验证。'|Set-Content "$stage/README.txt" -Encoding utf8BOM
$zip="$stage-HK-1.5.12620-win64.zip"
Compress-Archive -Path "$stage/BepInEx","$stage/README.txt" -DestinationPath $zip -Force
$archive=[IO.Compression.ZipFile]::OpenRead((Resolve-Path $zip))
try {
 $files=@($archive.Entries|Where-Object Name)
 if($files.Count -ne 18){throw 'Unexpected package size'}
 foreach($f in $files){
  $stream=$f.Open()
  try{$hash=(Get-FileHash -InputStream $stream).Hash}finally{$stream.Dispose()}
  if($hash -ne (Get-FileHash "$stage/$($f.FullName)").Hash){throw $f.FullName}
  if($f.Name -notin 'HazelKnight.dll','README.txt','CherryBolt.png' -and $hash -ne (Get-FileHash "$base/$($f.FullName)").Hash){throw $f.FullName}
 }
} finally {$archive.Dispose()}
Write-Output $zip



