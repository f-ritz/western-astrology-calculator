# Windows CI: exercise silent installation, shortcuts, installed binary and uninstallation.
$ErrorActionPreference = 'Stop'
$root = Split-Path $PSScriptRoot -Parent
$setup = Join-Path $root 'dist\Western_Astrology_Calculator_Setup.exe'
$portable = Join-Path $root 'dist\Western_Astrology_Calculator.exe'
$install = Join-Path $env:RUNNER_TEMP 'Western Astrology Calculator Test'
$app = Join-Path $install 'Western_Astrology_Calculator.exe'
$name = 'Western Astrology Calculator.lnk'
$menu = Join-Path ([Environment]::GetFolderPath('Programs')) $name
$desktop = Join-Path ([Environment]::GetFolderPath('DesktopDirectory')) $name

function Invoke-Checked([string]$Path, [string[]]$Arguments) {
    $p = Start-Process -FilePath $Path -ArgumentList $Arguments -Wait -PassThru
    if ($p.ExitCode -ne 0) { throw "$Path failed (exit $($p.ExitCode))." }
}

try {
    Invoke-Checked $setup @('/VERYSILENT', '/SUPPRESSMSGBOXES', '/NORESTART', '/SP-', "/DIR=`"$install`"", '/TASKS=desktopicon')
    foreach ($path in @($app, $menu, $desktop, (Join-Path $install 'LICENSE'), (Join-Path $install 'DEPENDENCIES.md'))) {
        if (-not (Test-Path $path)) { throw "Expected installed artifact missing: $path" }
    }
    if ((Get-FileHash $app).Hash -ne (Get-FileHash $portable).Hash) {
        throw 'Installed executable differs from portable build.'
    }
    $shell = New-Object -ComObject WScript.Shell
    if ($shell.CreateShortcut($menu).TargetPath -ne $app -or $shell.CreateShortcut($desktop).TargetPath -ne $app) {
        throw 'Shortcut target is incorrect.'
    }
    $registry = 'HKCU:\Software\Microsoft\Windows\CurrentVersion\Uninstall\{D8B8E02B-0D62-4AFB-BAD2-3DFB3D710052}_is1'
    if ((Get-ItemProperty $registry).DisplayName -ne 'Western Astrology Calculator') {
        throw 'Add/Remove Programs registration missing.'
    }
    Invoke-Checked $app @('--self-test')
    Write-Host 'Installed application, shortcuts, registration and executable verified.'
} finally {
    if (Test-Path $install) {
        $uninstaller = Get-ChildItem $install -Filter 'unins*.exe' | Select-Object -First 1
        if ($uninstaller) {
            Invoke-Checked $uninstaller.FullName @('/VERYSILENT', '/SUPPRESSMSGBOXES', '/NORESTART')
        }
    }
}
foreach ($path in @($app, $menu, $desktop, $registry)) {
    if (Test-Path $path) { throw "Uninstall left an application artifact: $path" }
}
Write-Host 'Uninstallation verified.'
