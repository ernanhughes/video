Add-Type -AssemblyName System.Speech
$s = New-Object System.Speech.Synthesis.SpeechSynthesizer
$s.SelectVoice('Microsoft Zira Desktop')
$s.Rate = 1
$s.SetOutputToWaveFile('C:\Projects\video\productions\vp-01\audio\d04.raw.wav')
$s.Speak('Compute helps. But compute is not the dangerous part.')
$s.Dispose()
