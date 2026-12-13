Add-Type -AssemblyName System.Speech
$s = New-Object System.Speech.Synthesis.SpeechSynthesizer
$s.SelectVoice('Microsoft Zira Desktop')
$s.Rate = 1
$s.SetOutputToWaveFile('C:\Projects\video\productions\vp-02\audio\d13.raw.wav')
$s.Speak('Wash. You''re not having your one good day smelling like a haunted router.')
$s.Dispose()
