$ErrorActionPreference='Stop'
Set-Location (Split-Path -Parent $PSScriptRoot)
$out=(Resolve-Path result_show/1.0/slash-90).Path
$rows=Import-Csv result_show/1.0/original-slash-frames/frames.csv|Where-Object visible -eq True|Group-Object sprite|ForEach-Object {$_.Group[0]}
$keys=[regex]::Matches((Get-Content result_show/1.0/ink-61/SlashRule.cs -Raw),'case "([^"]+)": return (\d+);')|Where-Object {[int]$_.Groups[2].Value -ge 10 -and [int]$_.Groups[2].Value -le 37}|ForEach-Object {$_.Groups[1].Value}
if($keys.Count -ne 28){throw "slots $($keys.Count)"}
$frames=foreach($key in $keys){$rows|Where-Object sprite -eq $key}
$js=Get-Content src/pack-slash90.js -Raw
"<body><script>$js
pack($($frames|ConvertTo-Json -Compress)).catch(e=>document.body.textContent=e.stack)</script>"|Set-Content "$out/pack.html"
$chrome='C:/Program Files/Google/Chrome/Application/chrome.exe'
$profile=Join-Path $env:TEMP ('slash90-'+[guid]::NewGuid())
$html=& $chrome --headless --disable-gpu --allow-file-access-from-files "--user-data-dir=$profile" --no-first-run --virtual-time-budget=9000 --dump-dom ([uri]"$out/pack.html").AbsoluteUri 2>$null|Out-String
$encoded=(($html -split '<body>')[1] -split '</body>')[0].Trim().Split('|')
if($encoded.Count -ne 4){throw $encoded[0].Substring(0,[math]::Min(230,$encoded[0].Length))}
$names='MintSlash','compare','all'
for($i=0;$i -lt 3;$i++){[IO.File]::WriteAllBytes("$out/$($names[$i]).png",[Convert]::FromBase64String($encoded[$i]))}
$encoded[3]|Set-Content "$out/coverage.json"

