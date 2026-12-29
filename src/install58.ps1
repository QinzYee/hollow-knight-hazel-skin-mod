$ErrorActionPreference='Stop'
Set-Location (Split-Path -Parent $PSScriptRoot)
$log='result_show/1.0/ink-58/install.log'
function Write-InstallStatus($message){Add-Content $log "$(Get-Date -Format s) $message"}
try{
 $plugins='BepInEx/plugins/HazelKnight'
 $live="F:/Game/steam/steamapps/common/Hollow Knight/$plugins"
 $old="dist/HazelKnight-1.0.0-test57/$plugins"
 $new="dist/HazelKnight-1.0.0-test58/$plugins"
 $hash=(Get-FileHash "$new/NailArts.png").Hash
 $prev=Get-CimInstance Win32_Process -Filter 'ProcessId=46460'
 if($prev -and $prev.CommandLine -like '*src/install57.ps1*'){
  Write-InstallStatus 'Waiting for Test 57 installer after game exit'
  Wait-Process -Id 46460 -ErrorAction SilentlyContinue
 }
 while($game=Get-Process hollow_knight -ErrorAction SilentlyContinue){Write-InstallStatus 'Waiting for game exit';$game|Wait-Process -ErrorAction SilentlyContinue}
 foreach($file in Get-ChildItem $old -File){
  if((Get-FileHash "$live/$($file.Name)").Hash -ne (Get-FileHash $file.FullName).Hash){throw "Unexpected base $($file.Name)"}
 }
 $backup="archive/test57-before-58-$(Get-Date -Format yyyyMMdd-HHmmss)"
 New-Item -ItemType Directory $backup|Out-Null
 $temp=Join-Path $live ('art58-'+[guid]::NewGuid()+'.tmp')
 Copy-Item "$new/NailArts.png" $temp
 if((Get-FileHash $temp).Hash -ne $hash){throw 'Package changed'}
 if(Get-Process hollow_knight -ErrorAction SilentlyContinue){throw 'Game reopened'}
 [IO.File]::Replace($temp,"$live/NailArts.png",(Join-Path (Resolve-Path $backup).Path 'NailArts.png'))
 if((Get-FileHash "$live/NailArts.png").Hash -ne $hash){throw 'Texture verification failed'}
 Write-InstallStatus "Test 58 installed and verified. Backup $backup"
}catch{Write-InstallStatus "Stopped $_";throw}
