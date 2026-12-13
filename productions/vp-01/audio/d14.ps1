Add-Type -AssemblyName System.Speech
$s = New-Object System.Speech.Synthesis.SpeechSynthesizer
$s.SelectVoice('Microsoft David Desktop')
$s.Rate = 0
$s.SetOutputToWaveFile('C:\Projects\video\productions\vp-01\audio\d14.raw.wav')
$s.Speak('They will learn what serious institutions reward.')
$s.Dispose()
