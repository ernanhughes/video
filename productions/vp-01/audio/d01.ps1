Add-Type -AssemblyName System.Speech
$s = New-Object System.Speech.Synthesis.SpeechSynthesizer
$s.SelectVoice('Microsoft David Desktop')
$s.Rate = 0
$s.SetOutputToWaveFile('C:\Projects\video\productions\vp-01\audio\d01.raw.wav')
$s.Speak('If he is right, what is the limiting factor?')
$s.Dispose()
