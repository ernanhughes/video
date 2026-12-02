$ErrorActionPreference = "Stop"
$py = "C:\Projects\video\venv\Scripts\python.exe"
$anim = ".tools/anime03/walk-sands/anim_aria_72f.json"
$assets = ".tools/anime04/assets-thirdparty"
$shots = @(
  @("shot_f02_establish", "f02", $true),
  @("shot_f03_book", "f03", $false),
  @("shot_f04_approach", "f04", $true),
  @("shot_f05_pickup", "f05", $false),
  @("shot_f06_placed", "f06", $false),
  @("shot_f07_settle", "f07", $false),
  @("shot_f08_close", "f08", $true)
)
foreach ($s in $shots) {
  $cmd = "$py tools/anime02/run_shot.py --manifest tools/anime08/manifests/$($s[0]).json --work .tools/anime08/$($s[1]) --assets-root $assets"
  if ($s[2]) { $cmd += " --anim-json $anim" }
  Write-Output "RENDER $($s[0])"
  Invoke-Expression $cmd 2>&1 | Select-Object -Last 1
}
Write-Output "FILM_SHOTS_DONE"
