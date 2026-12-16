# Launch inside a freshly extracted lab. No installation into WoW.
$ErrorActionPreference='Stop'
Set-Location $PSScriptRoot
function Invoke-LabPython {
    & ..\labenv\Scripts\python.exe @args
    if ($LASTEXITCODE -ne 0) { throw "Benchmark failed ($LASTEXITCODE)" }
}
if (!(Test-Path ..\labenv\Scripts\python.exe)) {
    py -3.14 -m venv ..\labenv
    if ($LASTEXITCODE -ne 0) { throw "Python 3.14 required" }
}
Invoke-LabPython -m pip install -r requirements.txt
Invoke-LabPython fetch.py
& .\synth.ps1
foreach ($group in 'shipping','dev','holdout','commands','australia') {
    Invoke-LabPython bench.py $group base
}
Invoke-LabPython compare_pr4.py
Invoke-LabPython short.py
Invoke-LabPython scoped.py
Invoke-LabPython retest4.py
Invoke-LabPython score.py
Invoke-LabPython guards.py
Invoke-LabPython narrow.py
Invoke-LabPython short_score.py
Invoke-LabPython report.py
