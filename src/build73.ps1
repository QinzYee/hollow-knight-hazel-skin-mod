param([string]$GameData='F:/Game/steam/steamapps/common/Hollow Knight/hollow_knight_Data', [ValidateSet('73','74','76','77','78','79','80','81','82','83','84','85','86','87','88')][string]$Version='73',
 [switch]$Legacy78, [string]$BepInExCore)
if($Legacy78 -and ($Version -ne '88' -or !$PSBoundParameters.ContainsKey('GameData'))){throw 'Use -Version 88 -GameData <1.5.78.11833 data folder> -Legacy78'}
$gameVersion=if($Legacy78){'1.5.78.11833'}else{'1.5.12620'}
$ErrorActionPreference='Stop'
Set-Location (Split-Path -Parent $PSScriptRoot)
$encounter = [int]$Version -ge 77
$base=if($Version -eq '88'){'dist/HazelKnight-1.0.0-test87'}elseif($Version -eq '87'){'dist/HazelKnight-1.0.0-test86'}elseif($Version -eq '86'){'dist/HazelKnight-1.0.0-test85'}elseif($Version -eq '85'){'dist/HazelKnight-1.0.0-test84'}elseif($Version -eq '84'){'dist/HazelKnight-1.0.0-test83'}elseif($Version -eq '83'){'dist/HazelKnight-1.0.0-test82'}elseif($Version -eq '82'){'dist/HazelKnight-1.0.0-test81'}elseif($Version -eq '81'){'dist/HazelKnight-1.0.0-test80'}elseif($encounter){'dist/HazelKnight-1.0.0-test76'}else{'dist/HazelKnight-1.0.0-test71'}
$feature="DASH$Version"
if($encounter){$feature='ENCOUNTERS'}
if([int]$Version -ge 78){$feature+=',MORPH78'}
if([int]$Version -ge 79){$feature+=',FINAL79'}
if($Version -eq '80'){$feature+=',SEAM80'}
if([int]$Version -ge 81){$feature+=',SHADE81'}
if([int]$Version -ge 82){$feature+=',DASH82'}
if($Version -eq '83'){$feature+=',SCREAM83'}
if($Version -eq '84'){$feature+=',WAKE84'}
if($Version -eq '85'){$feature+=',WAKE84,DOTS85'}
if($Version -eq '86'){$feature+=',WAKE84,DOTS85,WINGS86'}
if($Version -eq '87'){$feature+=',WAKE84,DOTS85,WINGS87'}
if($Version -eq '88'){$feature+=',WAKE84,DOTS85,WINGS87,ORDER88'}
$stage="dist/HazelKnight-1.0.0-test$Version"
if($Legacy78){
 $feature+=',HK_LEGACY'
 $stage+="-HK-$gameVersion"
 if((Get-FileHash "$GameData/Managed/Assembly-CSharp.dll").Hash -ne 'FCC01E0DF1B841A8FAF6B5E39F27030F63204AD02F430B3DEFA262134AE4E8A0'){throw 'Expected unmodified Steam 1.5.78.11833 Managed folder'}
}
$plugins='BepInEx/plugins/HazelKnight'
$target="$stage/$plugins"
New-Item -ItemType Directory -Force -Path $target|Out-Null
Copy-Item "$base/$plugins/*" -Destination $target -Force
$folder=if($Version -eq '88'){'scream-88'}elseif($Version -eq '87'){'wings-87'}elseif($Version -eq '86'){'wings-86'}elseif($Version -eq '85'){'dots-85'}elseif($Version -eq '84'){'dash-84'}elseif($Version -eq '83'){'scream-83'}elseif($Version -eq '82'){'transitions-82'}elseif($Version -eq '81'){'shade-81'}elseif($encounter){"encounters-$Version"}else{"dash-down-$Version"}
if($Legacy78){$folder+="-HK-$gameVersion"}
New-Item -ItemType Directory -Force -Path "result_show/1.0/$folder"|Out-Null
$out=(Resolve-Path "result_show/1.0/$folder").Path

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
if($BepInExCore){$bep=$BepInExCore}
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
if($encounter){
 if([int]$Version -ge 81){
  if($Version -eq '84'){
   $legacy='F:/vibe_project/hollow_hazel_history/20261230-test63/dist/HazelKnight-0.5.58/BepInEx/plugins/HazelKnight'
   uv run --offline --no-project --with pillow python src/pack_wake84.py $legacy $target $out
   if($LASTEXITCODE){throw 'Shadow wake packing'}
  }elseif([int]$Version -lt 83){
  $scriptName=if($Version -eq '82'){'src/shadow82.py'}else{'src/shade81.py'}
  uv run --offline --no-project --with numpy --with scipy --with pillow --with UnityPy --with typetreegeneratorapi --with imageio-ffmpeg python $scriptName $GameData $target $out
  if($LASTEXITCODE){throw 'Shade transition atlas'}
  }
  Copy-Item result_show/1.0/encounters-80/rules.tsv "$out/rules.tsv" -Force
  & $csc /nologo "/define:$feature" "/out:$out/CheckArrival.exe" src\ArrivalRule.cs src\CheckArrival.cs
  if($LASTEXITCODE){throw 'Arrival checks compilation'}
  & "$out/CheckArrival.exe"
 }else{
  uv run --offline --no-project --with numpy --with scipy --with pillow --with UnityPy --with typetreegeneratorapi --with imageio-ffmpeg python src/encounters79.py $GameData $target $out $Version
 }
 if($LASTEXITCODE){throw 'Encounter art'}
 & $csc /nologo "/define:$feature" "/out:$out/CheckEncounters.exe" src\FrameRule.cs src\Encounters.cs src\CheckEncounters.cs
 if($LASTEXITCODE){throw 'Encounter checks compilation'}
 & "$out/CheckEncounters.exe" $target "$out/rules.tsv"
 if($LASTEXITCODE){throw 'Encounter checks'}
}elseif($Version -eq '76'){
 uv run --offline --no-project --with numpy --with scipy --with pillow --with UnityPy --with typetreegeneratorapi --with imageio-ffmpeg python src/dash76.py $GameData $target $out
}else{
 uv run --offline --no-project --with pillow python src/pack_dash73.py "$base/$plugins" $target $out $Version
}
if($LASTEXITCODE){throw 'Dash Down atlas'}
if((Get-FileHash "$base/$plugins/Birth.png").Hash -ne (Get-FileHash "$target/Birth.png").Hash){throw 'Birth.png'}
foreach($test in 'CheckAll45','CheckRoar62','CheckBench','CheckMagic46'){
 & $csc /nologo "/out:$out/$test.exe" src\FrameRule.cs "src\$test.cs"
 if($LASTEXITCODE){throw $test}
 & "$out/$test.exe" "$target/Hazel.tsv" "$out/$test.tsv"
 if($LASTEXITCODE){throw $test}
}
if($Legacy78){
 uv run --no-project --with UnityPy --with typetreegeneratorapi python src/check_legacy78.py --prepare $g "$target/Hazel.tsv" "$out/legacy-frames.csv"
 if($LASTEXITCODE){throw 'Legacy frame conversion failed'}
 & "$out/CheckAll45.exe" "$target/Hazel.tsv" "$out/CheckAll45.tsv" "$out/legacy-frames.csv"
 if($LASTEXITCODE){throw 'Legacy frame coverage failed'}
}
$mapped=Import-Csv "$out/CheckAll45.tsv" -Delimiter "`t" | Where-Object resolved
$dash=@($mapped | Where-Object slot -eq '79')
$expected=if([int]$Version -ge 84){1167}elseif([int]$Version -ge 81){1161}else{1159}
if($mapped.Count -ne $expected -or $dash.Count -ne 5){throw 'Missing player frames'}
& $csc /nologo "/out:$out/CheckAcquire47.exe" src\AcquireRule.cs src\CheckAcquire47.cs
if($LASTEXITCODE){throw 'acquire compile'}
& "$out/CheckAcquire47.exe" $target
if($LASTEXITCODE){throw 'acquire'}
& $csc /nologo "/out:$out/CheckWeb66.exe" src\Web66.cs src\CheckWeb66.cs
if($LASTEXITCODE){throw 'web compile'}
& "$out/CheckWeb66.exe"
if($LASTEXITCODE){throw 'web check'}
& $csc /nologo "/out:$out/CheckBirth68.exe" src\Birth68.cs src\CheckBirth68.cs
if($LASTEXITCODE){throw 'birth compile'}
& "$out/CheckBirth68.exe"
if($LASTEXITCODE){throw 'birth check'}
$refs=@('mscorlib','System','System.Core','netstandard','UnityEngine','UnityEngine.CoreModule','UnityEngine.ImageConversionModule','UnityEngine.Physics2DModule','UnityEngine.ParticleSystemModule','UnityEngine.VideoModule','Assembly-CSharp')
if(!$Legacy78){$refs+=@('TeamCherry.TK2D','TeamCherry.SharedUtils')}
$refs=$refs | ForEach-Object {"/r:$g/Managed/$_.dll"}
& $csc /nologo /noconfig /nostdlib+ /target:library "/define:SHADE42,SHRIEK43,BENCH44,DEATH45,MAGIC46,ACQUIRE47,STAG48,BOLT49,SLASH50,BELL52,EDGE53,EDGE54,INK57,ROAR62,STORY63,SIT64,SIT65,WEB66,INK67,BIRTH68,DEPTH69,CLIP70,CLIP71,$feature" /optimize+ "/out:$target/HazelKnight.dll" $refs "/r:$bep/BepInEx.dll" "/r:$bep/0Harmony.dll" src\PreviewV1.cs src\DashDots.cs src\JumpWings.cs src\WingsVfx.cs src\Encounters.cs src\Birth68.cs src\Web66.cs src\Bolt49.cs src\BellCharge.cs src\BoltRule.cs "$out\SlashRule.cs" src\Rider48.cs src\DeathActors.cs src\MagicActors.cs src\AcquireActors.cs src\AcquireRule.cs src\FrameRule.cs src\QuakeVfx.cs src\ScreamVfx.cs src\DreamArrival.cs src\ArrivalRule.cs
if($LASTEXITCODE){throw 'Compile failed'}

$lines=Get-Content "$base/README.txt" -Encoding utf8
$lines[0]=$lines[0].Replace('1.5.12620',$gameVersion)
$extra=2*[int]([int]$Version -ge 78)
if([int]$Version -ge 84){$extra++}
$changes=@{'88'='白吼光柱保留原场景层级，施法时将角色显示在光柱前方';'87'='恢复 0.5.58 帝王之翼原有光效，散落羽毛约 30% 为随机薄荷绿';'86'='二段跳灰色翼面与薄荷绿边光，约 18% 散落羽毛随机变绿';'85'='黑冲圆点少量随机薄荷绿，保留 Test 84 拖尾与刃光';'84'='恢复 0.5.58 黑绿冲刺拖尾、锋利之影刃光和命中特效，保留 Test 83 白吼修复';'83'='白吼主体与底部光效保留原生渲染层和排序';'82'='两种暗影下冲恢复白色面具时的五帧卷发跟随';'81'='暗影披风获取的两张过渡图，含主角和剧情替身';'80'='诺斯克虫腿接续和校服朝向修正，含 Test 79 终战';'77'='诺斯克沿途假身和战前待机';'78'='诺斯克拟态和扭头变身';'79'='诺斯克拟态、变身和辐光终战替身'}
$summary=if($encounter){$changes[$Version]}else{'出生地使用 Test 71 原画，绘制普通下冲 5 帧'}
($lines[0] -replace 'Test [0-9]+',"Test $Version"),$lines[1],"合并 BepInEx 到游戏根目录。请保留全部 $(24+$extra) 个插件文件。",$lines[3],"$summary。仅离线验证。"|Set-Content "$stage/README.txt" -Encoding utf8BOM
$zip=if($Legacy78){"$stage-win64.zip"}else{"$stage-HK-$gameVersion-win64.zip"}
Compress-Archive -Path "$stage/BepInEx","$stage/README.txt" -DestinationPath $zip -Force
$archive=[IO.Compression.ZipFile]::OpenRead((Resolve-Path $zip))
try {
 $files=@($archive.Entries|Where-Object Name)
 if($files.Count -ne (25+$extra)){throw 'Unexpected package size'}
 foreach($f in $files){
  $stream=$f.Open()
  try{$hash=(Get-FileHash -InputStream $stream).Hash}finally{$stream.Dispose()}
  if($hash -ne (Get-FileHash "$stage/$($f.FullName)").Hash){throw $f.FullName}
  if($Legacy78 -and $f.Name -eq 'Hazel.tsv'){continue}
  if($Version -eq '84'){
   if($f.Name -notin 'README.txt','HazelKnight.dll','Hazel.png','Hazel.tsv','ShadowWake.png' -and $hash -ne (Get-FileHash "$base/$($f.FullName)").Hash){throw $f.FullName}
   continue
  }
  if($Version -in '83','85','86','87','88'){
   if($f.Name -notin 'README.txt','HazelKnight.dll' -and $hash -ne (Get-FileHash "$base/$($f.FullName)").Hash){throw $f.FullName}
   continue
  }
  if($Version -eq '82'){
   if($f.Name -notin 'README.txt','Hazel.png','Hazel.tsv','HazelKnight.dll' -and $hash -ne (Get-FileHash "$base/$($f.FullName)").Hash){throw $f.FullName}
   continue
  }
  if($Version -eq '81'){
   if($f.Name -notin 'README.txt','Hazel.png','Hazel.tsv','ShadeCloak.png','HazelKnight.dll' -and $hash -ne (Get-FileHash "$base/$($f.FullName)").Hash){throw $f.FullName}
   continue
  }
  if($f.Name -notin 'README.txt','Encounters.png','NoskUniform.bin','HazelKnight.dll' -and ($encounter -or $f.Name -notin 'Hazel.png','Hazel.tsv') -and $hash -ne (Get-FileHash "$base/$($f.FullName)").Hash){throw $f.FullName}
 }
} finally {$archive.Dispose()}
Write-Output $zip






