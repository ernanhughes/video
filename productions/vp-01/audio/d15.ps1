Add-Type -AssemblyName System.Speech
$s = New-Object System.Speech.Synthesis.SpeechSynthesizer
$s.SelectVoice('Microsoft David Desktop')
$s.Rate = 0
$s.SetOutputToWaveFile('C:\Projects\video\productions\vp-01\audio\d15.raw.wav')
$s.Speak('Your role is not advocacy. It is interpretation.')
$s.Dispose()
