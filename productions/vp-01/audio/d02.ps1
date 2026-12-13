Add-Type -AssemblyName System.Speech
$s = New-Object System.Speech.Synthesis.SpeechSynthesizer
$s.SelectVoice('Microsoft Zira Desktop')
$s.Rate = 1
$s.SetOutputToWaveFile('C:\Projects\video\productions\vp-01\audio\d02.raw.wav')
$s.Speak('To demonstrate the loop? Almost nothing. A laptop. A small model. A toy environment.')
$s.Dispose()
