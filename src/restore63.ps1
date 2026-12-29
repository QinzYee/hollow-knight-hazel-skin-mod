param([Parameter(Mandatory)][string]$Archive)
$ErrorActionPreference='Stop'
$root=Split-Path -Parent $PSScriptRoot
$archiveRoot=(Resolve-Path -LiteralPath $Archive).Path
$files=Import-Csv (Join-Path $PSScriptRoot '../docs/v1.0/build63-inputs.csv')
foreach($f in $files){
    $rel=$f.path
    if($rel -notmatch '^(dist/HazelKnight-1\.0\.0-test62/|art/original-vfx/manifest\.json$)' -or $rel.Contains('..')){throw $rel}
    $src=Join-Path $archiveRoot $rel
    $dst=Join-Path $root $rel
    if((Get-FileHash -LiteralPath $src).Hash -ne $f.sha256){throw "Archive mismatch $rel"}
    if((Test-Path -LiteralPath $dst) -and (Get-FileHash -LiteralPath $dst).Hash -ne $f.sha256){throw "Local change $rel"}
}
foreach($f in $files){
    $dst=Join-Path $root $f.path
    if(!(Test-Path -LiteralPath $dst)){
        New-Item -ItemType Directory -Force -Path (Split-Path $dst)|Out-Null
        [IO.File]::Copy((Join-Path $archiveRoot $f.path),$dst,$false)
    }
    if((Get-FileHash -LiteralPath $dst).Hash -ne $f.sha256){throw $dst}
}
Write-Output "Verified $($files.Count) inputs"
