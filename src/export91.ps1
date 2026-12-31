$ErrorActionPreference='Stop'
Set-Location (Split-Path -Parent $PSScriptRoot)
$out=(New-Item -ItemType Directory -Force result_show/1.0/slash-91).FullName
$js=Get-Content src/contrast91.js -Raw
"<body><script>$js</script>"|Set-Content "$out/export.html" -Encoding utf8
$chrome='C:/Program Files/Google/Chrome/Application/chrome.exe'
$profile=Join-Path $env:TEMP ('hazel91-'+[guid]::NewGuid())
$html=& $chrome --headless --disable-gpu --allow-file-access-from-files "--user-data-dir=$profile" --no-first-run --virtual-time-budget=9000 --dump-dom ([uri]"$out/export.html").AbsoluteUri 2>$null | Out-String
$encoded=(($html -split '<body>')[1] -split '</body>')[0].Trim()
if(!$encoded.StartsWith('iVBOR')){throw 'Atlas verification failed'}
[IO.File]::WriteAllBytes("$out/MintSlash.png",[Convert]::FromBase64String($encoded))
Get-FileHash "$out/MintSlash.png"
