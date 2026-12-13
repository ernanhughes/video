Add-Type -AssemblyName System.Speech
$s = New-Object System.Speech.Synthesis.SpeechSynthesizer
$s.SelectVoice('Microsoft David Desktop')
$s.Rate = 2
$s.SetOutputToWaveFile('C:\Projects\video\productions\awakening-v1\level0\assets\s6-theo-3.wav')
$s.Speak('Step back from the desk.')
$s.Dispose()
