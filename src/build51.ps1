param([string]$GameData='F:/Game/steam/steamapps/common/Hollow Knight/hollow_knight_Data')
$ErrorActionPreference='Stop'
Set-Location (Split-Path -Parent $PSScriptRoot)
$base='dist/HazelKnight-1.0.0-test50'
$stage='dist/HazelKnight-1.0.0-test51'
$plugins='BepInEx/plugins/HazelKnight'
$target="$stage/$plugins"
New-Item -ItemType Directory -Force -Path $target|Out-Null
Copy-Item "$base/$plugins/*" -Destination $target -Force
$out=(New-Item -ItemType Directory -Force 'result_show/1.0/bolt-51').FullName
Copy-Item result_show/1.0/bolt-study-49/bolt-short.png $out -Force
$clips=((Get-Content art/original-vfx/manifest.json -Raw|ConvertFrom-Json).groups[0].rows[1].clips|ConvertTo-Json -Depth 15 -Compress)
$chrome='C:/Program Files/Google/Chrome/Application/chrome.exe'
$profile=Join-Path $env:TEMP ('bolt-'+[guid]::NewGuid())
$js=(Get-Content src/bolt49.js -Raw)+(Get-Content src/trail51.js -Raw)
"<body><script>$js
pack($clips,wake).catch(e=>document.body.textContent=e.stack)</script>"|Set-Content "$out/pack.html" -Encoding utf8
$html=& $chrome --headless --disable-gpu --allow-file-access-from-files "--user-data-dir=$profile" --no-first-run --virtual-time-budget=5000 --dump-dom ([uri]"$out/pack.html").AbsoluteUri 2>$null | Out-String
if(($html -join '') -notmatch '<body>data:image/png;base64,([^<]+)</body>'){throw ($html|Select-Object -Last 3|Out-String)}
[IO.File]::WriteAllBytes((Join-Path (Resolve-Path $target).Path 'CherryBolt.png'),[Convert]::FromBase64String($Matches[1]))
$lines=Get-Content "$base/README.txt" -Encoding utf8
$old=[Convert]::ToBase64String([IO.File]::ReadAllBytes((Resolve-Path "$base/$plugins/CherryBolt.png")))
$new=[Convert]::ToBase64String([IO.File]::ReadAllBytes((Resolve-Path "$target/CherryBolt.png")))
$preview=(Get-Content src/review51.html -Raw).Replace('DATA',$clips).Replace('__OLD__',"data:image/png;base64,$old").Replace('__NEW__',"data:image/png;base64,$new")
$preview|Set-Content "$out/test51.html" -Encoding utf8
$preview.Replace('running=true','running=false')|Set-Content "$out/still.html" -Encoding utf8
$lines[0].Replace('Test 50','Test 51'),$lines[1],'合并 BepInEx 到游戏根目录。请保留全部 18 个插件文件，包括 CherryBolt.png。',$lines[3],'Test 50 的纯贴图更新，DLL 仍显示 1.0.0.50。白波与黑波使用水平尾迹。仅离线验证。'|Set-Content "$stage/README.txt" -Encoding utf8BOM
$zip="$stage-HK-1.5.12620-win64.zip"
Compress-Archive -Path "$stage/BepInEx","$stage/README.txt" -DestinationPath $zip -Force
$archive=[IO.Compression.ZipFile]::OpenRead((Resolve-Path $zip))
try {
 $files=@($archive.Entries|Where-Object Name)
 if($files.Count -ne 19){throw 'Unexpected package size'}
 foreach($f in $files){
  $stream=$f.Open()
  try{$hash=(Get-FileHash -InputStream $stream).Hash}finally{$stream.Dispose()}
  if($hash -ne (Get-FileHash "$stage/$($f.FullName)").Hash){throw $f.FullName}
  if($f.Name -notin 'README.txt','CherryBolt.png' -and $hash -ne (Get-FileHash "$base/$($f.FullName)").Hash){throw $f.FullName}
 }
} finally {$archive.Dispose()}
Write-Output $zip

