# Requires Inno Setup 6.3+ and a built dist/Western_Astrology_Calculator.exe.
$ErrorActionPreference = 'Stop'
Push-Location $PSScriptRoot
try {
    if (-not (Test-Path 'dist/Western_Astrology_Calculator.exe')) {
        throw "Build the standalone application first: python build_exe.py"
    }
    $compiler = Get-Command ISCC.exe -ErrorAction SilentlyContinue
    $iscc = if ($compiler) { $compiler.Source } else {
        Join-Path ${env:ProgramFiles(x86)} 'Inno Setup 6\ISCC.exe'
    }
    if (-not (Test-Path $iscc)) {
        throw "Inno Setup 6.3 or later is required (https://jrsoftware.org/isinfo.php)."
    }
    $version = (python -c "from astro_core import VERSION; print(VERSION)").Trim()
    if ($LASTEXITCODE -ne 0 -or $version -notmatch '^\d+\.\d+\.\d+$') {
        throw "Could not read application version."
    }
    & $iscc "/DAppVersion=$version" "installer\windows.iss"
    if ($LASTEXITCODE -ne 0) { throw "Installer compilation failed." }
    if (-not (Test-Path 'dist/Western_Astrology_Calculator_Setup.exe')) {
        throw "Installer output missing."
    }
} finally {
    Pop-Location
}
