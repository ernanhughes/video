$ErrorActionPreference = "Stop"
$jobs = @(
  @("tools/anime05/manifests/shot_b1r1_w1.json", ".tools/anime05/b-r1w1", "", ""),
  @("tools/anime05/manifests/shot_b1r1_w2.json", ".tools/anime05/b-r1w2", "", ""),
  @("tools/anime05/manifests/shot_b1r1_w3.json", ".tools/anime05/b-r1w3", "", ""),
  @("tools/anime05/manifests/shot_b1r2_w1.json", ".tools/anime05/b-r2w1", "", ""),
  @("tools/anime05/manifests/shot_b1r2_w2.json", ".tools/anime05/b-r2w2", "", ""),
  @("tools/anime05/manifests/shot_b1r2_w3.json", ".tools/anime05/b-r2w3", "", ""),
  @("tools/anime05/manifests/shot_b1r3_w1.json", ".tools/anime05/b-r3w1", ".tools/anime05/anim_aria_90f.json", ""),
  @("tools/anime05/manifests/shot_b1r4_book.json", ".tools/anime05/b-r4book", "", ""),
  @("tools/anime05/manifests/shot_b1r6_neutral.json", ".tools/anime05/b-r6neutral", ".tools/anime03/walk-sands/anim_aria_72f.json", ""),
  @("tools/anime05/manifests/shot_b1r7_bluerug.json", ".tools/anime05/b-r7rug", "", "")
)
foreach ($j in $jobs) {
  $cmd = "C:\Projects\video\venv\Scripts\python.exe tools/anime02/run_shot.py --manifest $($j[0]) --work $($j[1]) --assets-root .tools/anime04/assets-thirdparty"
  if ($j[2] -ne "") { $cmd += " --anim-json " + $j[2] }
  Write-Output "RUN: $($j[0])"
  Invoke-Expression $cmd 2>&1 | Select-Object -Last 1
}
Write-Output "B-REVISIONS DONE"
