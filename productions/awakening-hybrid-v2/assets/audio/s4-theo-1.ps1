Add-Type -AssemblyName System.Speech
$s = New-Object System.Speech.Synthesis.SpeechSynthesizer
$s.SelectVoice('Microsoft David Desktop')
$s.Rate = 2
$s.SetOutputToWaveFile('C:\Projects\video\productions\awakening-v1\level0\assets\s4-theo-1.wav')
$s.Speak('Nothing is scheduled. Show me.')
$s.Dispose()
