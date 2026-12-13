Add-Type -AssemblyName System.Speech
$s = New-Object System.Speech.Synthesis.SpeechSynthesizer
$s.SelectVoice('Microsoft Zira Desktop')
$s.Rate = 1
$s.SetOutputToWaveFile('C:\Projects\video\productions\vp-01\audio\d08.raw.wav')
$s.Speak('It has to touch the world.')
$s.Dispose()
