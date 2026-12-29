param([string]$GameData='F:/Game/steam/steamapps/common/Hollow Knight/hollow_knight_Data')
$ErrorActionPreference='Stop'
Set-Location (Split-Path -Parent $PSScriptRoot)
$base='dist/HazelKnight-1.0.0-test57'
$stage='dist/HazelKnight-1.0.0-test58'
$plugins='BepInEx/plugins/HazelKnight'
$target="$stage/$plugins"
New-Item -ItemType Directory -Force -Path $target|Out-Null
Copy-Item "$base/$plugins/*" -Destination $target -Force
New-Item -ItemType Directory -Force -Path 'result_show/1.0/ink-58'|Out-Null
$out=(Resolve-Path 'result_show/1.0/ink-58').Path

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
$chrome='C:/Program Files/Google/Chrome/Application/chrome.exe'
$review=Get-Content src/review58.html -Raw
$review.Replace('ARTKEYS',($artKeys|ConvertTo-Json -Compress)).Replace('KEYS',($keys|ConvertTo-Json -Compress)).Replace('BASIC',$clips).Replace('SWORDS',($swords|ConvertTo-Json -Depth 12 -Compress))|Set-Content "$out/test58.html" -Encoding utf8
$profile=Join-Path $env:TEMP ('bolt-'+[guid]::NewGuid())
$js=Get-Content src/ink57.js -Raw
$js=$js.Substring(0,$js.IndexOf('function great'))+(Get-Content src/round58.js -Raw)+$js.Substring($js.IndexOf('function canvas'))
"<body><script>$js
pack($clips,$($swords|ConvertTo-Json -Depth 12 -Compress)).catch(e=>document.body.textContent=e.stack);
</script>"|Set-Content "$out/pack.html" -Encoding utf8
$html=& $chrome --headless --disable-gpu --allow-file-access-from-files "--user-data-dir=$profile" --no-first-run --virtual-time-budget=5000 --dump-dom ([uri]"$out/pack.html").AbsoluteUri 2>$null | Out-String
$dir=(Resolve-Path $target).Path
$encoded=(($html -split '<body>')[1] -split '</body>')[0].Trim().Split('|')
if($encoded.Count -ne 2){throw $encoded[0].Substring(0,[math]::Min(110,$encoded[0].Length))}
$names='MintSlash','NailArts'
for($i=0;$i -lt 2;$i++){[IO.File]::WriteAllBytes("$dir/$($names[$i]).png",[Convert]::FromBase64String($encoded[$i]))}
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
$lines=Get-Content "$base/README.txt" -Encoding utf8
$lines[0].Replace('Test 57','Test 58'),$lines[1],'合并 BepInEx 到游戏根目录。请保留全部 21 个插件文件，包括 NailArts.png。',$lines[3],'弧形剑技刀光，沿用 Test 57 普攻，保留原版帧序和范围。仅离线验证。'|Set-Content "$stage/README.txt" -Encoding utf8BOM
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
  if($f.Name -notin 'README.txt','NailArts.png' -and $hash -ne (Get-FileHash "$base/$($f.FullName)").Hash){throw $f.FullName}
 }
} finally {$archive.Dispose()}
Write-Output $zip

