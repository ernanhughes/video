
param([string]$TextFile, [string]$Out, [string]$Voice, [int]$Rate)
Add-Type -AssemblyName System.Speech
$s = New-Object System.Speech.Synthesis.SpeechSynthesizer
$s.SetOutputToWaveFile($Out)
if ($Voice) { $s.SelectVoice($Voice) }
$s.Rate = $Rate
$s.Speak([System.IO.File]::ReadAllText($TextFile))
$s.Dispose()
