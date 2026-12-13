Add-Type -AssemblyName System.Speech
$s = New-Object System.Speech.Synthesis.SpeechSynthesizer
$s.SelectVoice('Microsoft David Desktop')
$s.Rate = 0
$s.SetOutputToWaveFile('C:\Projects\video\productions\vp-02\audio\d10.raw.wav')
$s.Speak('I''m not promising tomorrow. I can''t. I''m asking for today.')
$s.Dispose()
