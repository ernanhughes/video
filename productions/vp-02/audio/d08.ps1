Add-Type -AssemblyName System.Speech
$s = New-Object System.Speech.Synthesis.SpeechSynthesizer
$s.SelectVoice('Microsoft David Desktop')
$s.Rate = 0
$s.SetOutputToWaveFile('C:\Projects\video\productions\vp-02\audio\d08.raw.wav')
$s.Speak('You, me, the dogs. Food. Rain. Bad coffee. Something stupid.')
$s.Dispose()
