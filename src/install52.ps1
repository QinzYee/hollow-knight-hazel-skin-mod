param([string]$Game='F:/Game/steam/steamapps/common/Hollow Knight')
$ErrorActionPreference='Stop'
Set-Location (Split-Path -Parent $PSScriptRoot)
$log='result_show/1.0/dash-52/install.log'
function Write-InstallStatus($message){Add-Content -LiteralPath $log -Value "$(Get-Date -Format s) $message" -Encoding utf8}
try{
 $plugins='BepInEx/plugins/HazelKnight'
 $live=Join-Path $Game $plugins
 $old="dist/HazelKnight-1.0.0-test51/$plugins"
 $new="dist/HazelKnight-1.0.0-test52/$plugins"
 $dll=Join-Path $live 'HazelKnight.dll'
 $hashes=@{}
 foreach($f in Get-ChildItem $new -File){$hashes[$f.Name]=(Get-FileHash $f.FullName).Hash}
 $sha=(Get-FileHash "$new/HazelKnight.dll").Hash
 $art=(Get-FileHash "$new/MintBell.png").Hash
 function Confirm-Base {
   foreach($f in Get-ChildItem $old -File){
     if((Get-FileHash "$live/$($f.Name)").Hash -ne (Get-FileHash $f.FullName).Hash){throw "Local change: $($f.Name)"}
   }
   if((Test-Path "$live/MintBell.png") -or (Test-Path "$live/BellPetals.png")){throw 'MintBell already exists'}
 }
 Confirm-Base
 $backup="archive/test51-before-52-$(Get-Date -Format yyyyMMdd-HHmmss)"
 New-Item -ItemType Directory -Path $backup|Out-Null
 Copy-Item -LiteralPath $live -Destination $backup -Recurse
 Write-InstallStatus "Backup $backup"
 while($running=Get-Process hollow_knight -ErrorAction SilentlyContinue|Where-Object {$_.Path -eq (Join-Path $Game 'hollow_knight.exe').Replace('/','\')}){
   Write-InstallStatus "Waiting for game exit $($running.Id)"
   $running|Wait-Process -ErrorAction SilentlyContinue
 }
 Confirm-Base
 if((Get-FileHash "$new/HazelKnight.dll").Hash -ne $sha -or (Get-FileHash "$new/MintBell.png").Hash -ne $art){throw 'Package changed'}
 if(Get-Process hollow_knight -ErrorAction SilentlyContinue){throw 'Game reopened'}
 foreach($name in $hashes.Keys){if((Get-FileHash "$new/$name").Hash -ne $hashes[$name]){throw "Package changed: $name"}}
 foreach($name in 'MintBell.png','BellPetals.png','Hazel.png'){
   Copy-Item -LiteralPath "$new/$name" -Destination $live -Force
   if((Get-FileHash "$live/$name").Hash -ne $hashes[$name]){throw $name}
 }
 if((Get-FileHash "$live/MintBell.png").Hash -ne $art){throw 'Texture failed verification'}
 $temp=Join-Path $live ('test52-'+[guid]::NewGuid()+'.tmp')
 Copy-Item -LiteralPath "$new/HazelKnight.dll" -Destination $temp
 [IO.File]::Replace($temp,$dll,(Join-Path (Resolve-Path $backup).Path 'original.dll.bak'))
 foreach($f in Get-ChildItem $new -File){
   if((Get-FileHash "$live/$($f.Name)").Hash -ne (Get-FileHash $f.FullName).Hash){throw "Mismatch $($f.Name)"}
 }
 Write-InstallStatus 'Test 52 installed and verified (20 files)'
}catch{Write-InstallStatus "Stopped: $_";throw}
