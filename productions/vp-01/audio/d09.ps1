Add-Type -AssemblyName System.Speech
$s = New-Object System.Speech.Synthesis.SpeechSynthesizer
$s.SelectVoice('Microsoft David Desktop')
$s.Rate = 0
$s.SetOutputToWaveFile('C:\Projects\video\productions\vp-01\audio\d09.raw.wav')
$s.Speak('Sultan is not the threat. He is a transmission point.')
$s.Dispose()
