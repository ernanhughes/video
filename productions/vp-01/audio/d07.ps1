Add-Type -AssemblyName System.Speech
$s = New-Object System.Speech.Synthesis.SpeechSynthesizer
$s.SelectVoice('Microsoft Zira Desktop')
$s.Rate = 1
$s.SetOutputToWaveFile('C:\Projects\video\productions\vp-01\audio\d07.raw.wav')
$s.Speak('Feedback from real systems. Real failures. Real consequences. Without that, it remains a loop on a board. With it, the system can adapt to the world.')
$s.Dispose()
