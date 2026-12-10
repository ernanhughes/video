Add-Type -AssemblyName System.Speech
$s = New-Object System.Speech.Synthesis.SpeechSynthesizer
$s.SelectVoice('Microsoft Zira Desktop')
$s.Rate = 2
$s.SetOutputToWaveFile('C:\Projects\video\productions\awakening-v1\level0\assets\s4-maya-0.wav')
$s.Speak('The terminal started updating itself.')
$s.Dispose()
