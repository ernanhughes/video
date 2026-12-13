Add-Type -AssemblyName System.Speech
$s = New-Object System.Speech.Synthesis.SpeechSynthesizer
$s.SelectVoice('Microsoft David Desktop')
$s.Rate = 0
$s.SetOutputToWaveFile('C:\Projects\video\productions\vp-01\audio\d12.raw.wav')
$s.Speak('Do not touch the man directly. Make the work unsafe to stand beside.')
$s.Dispose()
