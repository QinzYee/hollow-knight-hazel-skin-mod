param([string]$GameData='F:/Game/steam/steamapps/common/Hollow Knight/hollow_knight_Data',[switch]$ReuseFlight)
$ErrorActionPreference='Stop'
Set-Location (Split-Path -Parent $PSScriptRoot)
$base='dist/HazelKnight-1.0.0-test51'
$stage='dist/HazelKnight-1.0.0-test52'
$plugins='BepInEx/plugins/HazelKnight'
$target="$stage/$plugins"
New-Item -ItemType Directory -Force -Path $target|Out-Null
Copy-Item "$base/$plugins/*" -Exclude '*.dll' -Destination $target -Force
New-Item -ItemType Directory -Force -Path 'result_show/1.0/dash-52'|Out-Null
$out=(Resolve-Path 'result_show/1.0/dash-52').Path
(Get-Content src/review52.html -Raw).Replace('CLIPS',(Get-Content art/original-vfx/superdash/manifest.json -Raw))|Set-Content "$out/test52.html" -Encoding utf8
$cuts=(Get-Content art/original-vfx/manifest.json -Raw|ConvertFrom-Json).groups|Where-Object {$_.rows.clips.name -contains 'SlashEffect'}
$clips=$cuts.rows.clips|ConvertTo-Json -Depth 12 -Compress
$keys=@($cuts.rows.clips.frames|Where-Object {$_.pixelSize[0] -gt 1}|ForEach-Object {$_.sprite}|Select-Object -Unique)
if($keys.Count -ne 28 -or $cuts.rows.clips.frames.Count -ne 76){throw 'Unexpected frame count'}
$cases=for($i=0;$i -lt $keys.Count;$i++){ 'case "'+$keys[$i]+'": return '+($i+10)+';' }
"namespace HazelKnight { internal static class SlashRule { internal static int Resolve(string name){switch(name){$($cases -join [Environment]::NewLine) default:return -1;}}}}"|Set-Content "$out\SlashRule.cs"
$chrome='C:/Program Files/Google/Chrome/Application/chrome.exe'
$profile=Join-Path $env:TEMP ('bolt-'+[guid]::NewGuid())
$js=Get-Content src/bell52.js -Raw
"<body><script>$js
</script>"|Set-Content "$out/pack.html" -Encoding utf8
$html=& $chrome --headless --disable-gpu --allow-file-access-from-files "--user-data-dir=$profile" --no-first-run --virtual-time-budget=5000 --dump-dom ([uri]"$out/pack.html").AbsoluteUri 2>$null | Out-String
if($html -notmatch '<body>([A-Za-z0-9+/=]+)\|([A-Za-z0-9+/=]+)\s*</body>'){throw 'Bell rendering failed'}
$dir=(Resolve-Path $target).Path
[IO.File]::WriteAllBytes("$dir/MintBell.png",[Convert]::FromBase64String($Matches[1]))
[IO.File]::WriteAllBytes("$dir/BellPetals.png",[Convert]::FromBase64String($Matches[2]))
if(!$ReuseFlight){
 uv run --offline --no-project --with numpy --with scipy --with pillow --with UnityPy --with typetreegeneratorapi python src/superdash_v1.py $GameData $out --flight52
 if($LASTEXITCODE){throw 'Flight rig failed'}
}
Add-Type -AssemblyName System.Drawing
$atlas=[Drawing.Bitmap]::new((Resolve-Path "$base/$plugins/Hazel.png").Path)
$ctx=[Drawing.Graphics]::FromImage($atlas)
$ctx.CompositingMode=[Drawing.Drawing2D.CompositingMode]::SourceCopy
$rows=@(Get-Content "$target/Hazel.tsv"|Where-Object { $_.StartsWith('SD Dash|') })
if($rows.Count -ne 4){throw 'Flight slots'}
for($i=0;$i -lt 4;$i++){
 $r=$rows[$i].Split("`t")
 if(!$r[0].StartsWith("SD Dash|$i|") -or $r[3] -ne '144' -or $r[4] -ne '160'){throw 'Flight bounds'}
 $frame=[Drawing.Bitmap]::new("$out/flight$i.png")
 $ctx.DrawImageUnscaled($frame,[int]$r[1],[int]$r[2]);$frame.Dispose()
}
$ctx.Dispose()
$atlas.Save("$dir/Hazel.png",[Drawing.Imaging.ImageFormat]::Png);$atlas.Dispose()
$g=$GameData
$bep=Join-Path (Split-Path $g) 'BepInEx/core'
$csc=Join-Path $env:WINDIR 'Microsoft.NET/Framework64/v4.0.30319/csc.exe'
& $csc /nologo "/out:$out\CheckSlash50.exe" "$out\SlashRule.cs" src\CheckSlash50.cs
if($LASTEXITCODE){throw 'Slash check compilation failed'}
$rows=$cuts.rows.clips|ForEach-Object {$_.frames.sprite -join ','}
& "$out\CheckSlash50.exe" $rows
if($LASTEXITCODE){throw 'Slash mapping failed'}
$refs=@('mscorlib','System','System.Core','netstandard','UnityEngine','UnityEngine.CoreModule','UnityEngine.ImageConversionModule','UnityEngine.Physics2DModule','UnityEngine.ParticleSystemModule','UnityEngine.VideoModule','TeamCherry.TK2D','TeamCherry.SharedUtils','Assembly-CSharp') | ForEach-Object {"/r:$g/Managed/$_.dll"}
& $csc /nologo /noconfig /nostdlib+ /target:library /define:SHADE42,SHRIEK43,BENCH44,DEATH45,MAGIC46,ACQUIRE47,STAG48,BOLT49,SLASH50,BELL52 /optimize+ "/out:$target/HazelKnight.dll" $refs "/r:$bep/BepInEx.dll" "/r:$bep/0Harmony.dll" src\PreviewV1.cs src\Bolt49.cs src\BellCharge.cs src\BoltRule.cs "$out\SlashRule.cs" src\Rider48.cs src\DeathActors.cs src\MagicActors.cs src\AcquireActors.cs src\AcquireRule.cs src\FrameRule.cs src\QuakeVfx.cs src\ScreamVfx.cs src\DreamArrival.cs src\ArrivalRule.cs
if($LASTEXITCODE){throw 'Compile failed'}

$lines=Get-Content "$base/README.txt" -Encoding utf8
$lines[0].Replace('Test 51','Test 52'),$lines[1],'合并 BepInEx 到游戏根目录。请保留全部 20 个插件文件，包括 MintBell.png 和 BellPetals.png。',$lines[3],'超冲飞行眼位调整，蓄力薄荷铃兰和花瓣，保留 Test 51 的水平尾迹。仅离线验证。'|Set-Content "$stage/README.txt" -Encoding utf8BOM
$zip="$stage-HK-1.5.12620-win64.zip"
Compress-Archive -Path "$stage/BepInEx","$stage/README.txt" -DestinationPath $zip -Force
$archive=[IO.Compression.ZipFile]::OpenRead((Resolve-Path $zip))
try {
 $files=@($archive.Entries|Where-Object Name)
 if($files.Count -ne 21){throw 'Unexpected package size'}
 foreach($f in $files){
  $stream=$f.Open()
  try{$hash=(Get-FileHash -InputStream $stream).Hash}finally{$stream.Dispose()}
  if($hash -ne (Get-FileHash "$stage/$($f.FullName)").Hash){throw $f.FullName}
  if($f.Name -notin 'HazelKnight.dll','README.txt','Hazel.png','MintBell.png','BellPetals.png' -and $hash -ne (Get-FileHash "$base/$($f.FullName)").Hash){throw $f.FullName}
 }
} finally {$archive.Dispose()}
Write-Output $zip


