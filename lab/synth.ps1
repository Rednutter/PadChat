$ErrorActionPreference='Stop'
Set-Location $PSScriptRoot
$voice=New-Object -ComObject SAPI.SpVoice
foreach($split in 'dev','holdout'){
 $name=if($split -eq 'dev'){'David'}else{'Zira'}
 $token=$voice.GetVoices() | Where-Object {$_.GetDescription() -match $name}
 if(!$token){throw "Missing SAPI voice $name"}
 $voice.Voice=$token
 New-Item -ItemType Directory -Force "audio/$split" | Out-Null
 $i=0
 foreach($row in Import-Csv cases.psv -Delimiter '|'){
  $stream=New-Object -ComObject SAPI.SpFileStream
  $stream.Format.Type=18
  $stream.Open("$PSScriptRoot\audio\$split\$i.wav",3,$false)
  $voice.AudioOutputStream=$stream
  $null=$voice.Speak(($row.$split -creplace 'DPS','D P S'),0)
  $stream.Close()
  $i++
 }
 Write-Output "$split $i"
}
