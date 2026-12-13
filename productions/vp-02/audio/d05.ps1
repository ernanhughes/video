Add-Type -AssemblyName System.Speech
$s = New-Object System.Speech.Synthesis.SpeechSynthesizer
$s.SelectVoice('Microsoft Zira Desktop')
$s.Rate = 1
$s.SetOutputToWaveFile('C:\Projects\video\productions\vp-02\audio\d05.raw.wav')
$s.Speak('That sentence is trying too hard to be normal.')
$s.Dispose()
