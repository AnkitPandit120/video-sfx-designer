#requires -Version 5.1
[CmdletBinding()]
param([switch]$SmokeTest)
$ErrorActionPreference = 'Stop'
if ([Environment]::OSVersion.Platform -ne [PlatformID]::Win32NT) { throw 'Use the Python CLI on non-Windows systems.' }
if ([Threading.Thread]::CurrentThread.GetApartmentState() -ne 'STA') { throw 'Launch PowerShell with -STA.' }
Add-Type -AssemblyName System.Windows.Forms
Add-Type -AssemblyName System.Drawing
[Windows.Forms.Application]::EnableVisualStyles()

$src = Join-Path (Split-Path -Parent $PSScriptRoot) 'src'
if (-not (Test-Path -LiteralPath (Join-Path $src 'video_sfx_designer') -PathType Container)) { throw 'Keep this launcher inside the full repository.' }
$python = Get-Command py.exe -CommandType Application -ErrorAction SilentlyContinue | Select-Object -First 1
$prefix = @('-3')
if (-not $python) { $python = Get-Command python.exe -CommandType Application -ErrorAction SilentlyContinue | Select-Object -First 1; $prefix = @() }
if (-not $python) { throw 'Install Python 3.10 or newer and reopen the launcher.' }

function Invoke-CueCli([string[]]$Arguments) {
    $oldPath = $env:PYTHONPATH
    $oldEncoding = $env:PYTHONIOENCODING
    $oldConsole = [Console]::OutputEncoding
    try {
        $env:PYTHONPATH = $src
        $env:PYTHONIOENCODING = 'utf-8'
        [Console]::OutputEncoding = [Text.UTF8Encoding]::new($false)
        $ErrorActionPreference = 'Continue'
        $result = @(& $python.Source @prefix -m video_sfx_designer @Arguments 2>&1)
        $code = $LASTEXITCODE
        if ($code -ne 0) { throw ($result -join [Environment]::NewLine) }
        return ($result -join [Environment]::NewLine)
    } finally {
        $env:PYTHONPATH = $oldPath
        $env:PYTHONIOENCODING = $oldEncoding
        [Console]::OutputEncoding = $oldConsole
    }
}

$form = [Windows.Forms.Form]::new()
$form.Text = 'Video SFX Designer | Cue Sheet Tools'
$form.ClientSize = [Drawing.Size]::new(660, 340)
$form.MinimumSize = [Drawing.Size]::new(580, 310)
$form.StartPosition = 'CenterScreen'
function Place($control, [int]$x, [int]$y, [int]$w, [int]$h) {
    $control.SetBounds($x,$y,$w,$h)
    $form.Controls.Add($control)
}
$label = [Windows.Forms.Label]::new()
$label.Text = 'Choose a cue sheet JSON. Video and audio are not processed here.'
Place $label 16 16 620 22
$pathBox = [Windows.Forms.TextBox]::new()
$pathBox.Anchor = 'Top, Left, Right'
Place $pathBox 16 44 520 25
$browse = [Windows.Forms.Button]::new()
$browse.Text = 'Browse...'
$browse.Anchor = 'Top, Right'
Place $browse 548 43 96 27
$check = [Windows.Forms.Button]::new()
$check.Text = 'Validate'
Place $check 16 83 100 28
$format = [Windows.Forms.ComboBox]::new()
$format.DropDownStyle = 'DropDownList'
[void]$format.Items.AddRange([string[]]@('csv','tsv','json'))
$format.SelectedIndex = 0
Place $format 128 84 90 26
$save = [Windows.Forms.Button]::new()
$save.Text = 'Export as...'
Place $save 230 83 112 28
$status = [Windows.Forms.TextBox]::new()
$status.Multiline = $true
$status.ReadOnly = $true
$status.ScrollBars = 'Vertical'
$status.Anchor = 'Top, Bottom, Left, Right'
$status.Text = 'Pick a cue sheet to get started. Everything stays on this PC.'
Place $status 16 125 628 199
$browse.Add_Click({
    $dialog = [Windows.Forms.OpenFileDialog]::new()
    try {
        $dialog.Filter = 'Cue sheet JSON (*.json)|*.json'
        if ($dialog.ShowDialog($form) -eq [Windows.Forms.DialogResult]::OK) { $pathBox.Text = $dialog.FileName }
    } finally { $dialog.Dispose() }
})
function Get-SheetPath {
    if (-not (Test-Path -LiteralPath $pathBox.Text -PathType Leaf)) { throw 'Choose an existing cue sheet.' }
    return (Get-Item -LiteralPath $pathBox.Text).FullName
}
$check.Add_Click({
    try { $status.Text = Invoke-CueCli @('validate', (Get-SheetPath)) }
    catch { $status.Text = $_.Exception.Message }
})
$save.Add_Click({
    try {
        $inputFile = Get-SheetPath
        $kind = [string]$format.SelectedItem
        $dialog = [Windows.Forms.SaveFileDialog]::new()
        try {
            $dialog.DefaultExt = $kind
            $dialog.AddExtension = $true
            $dialog.OverwritePrompt = $false
            $dialog.Filter = "$($kind.ToUpperInvariant()) files (*.$kind)|*.$kind"
            $dialog.FileName = [IO.Path]::GetFileNameWithoutExtension($inputFile) + '-export.' + $kind
            if ($dialog.ShowDialog($form) -ne [Windows.Forms.DialogResult]::OK) { return }
            Invoke-CueCli @('export', $inputFile, '--format', $kind, '--output', $dialog.FileName) | Out-Null
            $status.Text = 'Exported ' + $dialog.FileName
        } finally { $dialog.Dispose() }
    } catch { $status.Text = $_.Exception.Message }
})
$script:smokeFailure = $null
$script:smokeRan = $false
if ($SmokeTest) {
    $form.Add_Shown({
        $script:smokeRan = $true
        $directory = Join-Path ([IO.Path]::GetTempPath()) ('video-sfx-smoke-' + [Guid]::NewGuid().ToString('N'))
        try {
            if (-not $form.IsHandleCreated) { throw 'WinForms window handle was not created.' }
            if ($form.Controls.Count -lt 7) { throw 'Expected desktop controls are missing.' }
            [void][IO.Directory]::CreateDirectory($directory)
            $example = Join-Path (Split-Path -Parent $PSScriptRoot) 'examples/motion-demo.json'
            $pathBox.Text = $example
            $check.PerformClick()
            if ($status.Text -notmatch 'Valid cue sheet \(3 cues\)') { throw ('Validate button failed: ' + $status.Text) }

            $bad = Join-Path $directory 'invalid.json'
            [IO.File]::WriteAllText($bad, '{"schema_version":1,"cues":[]}')
            $pathBox.Text = $bad
            $check.PerformClick()
            if ($status.Text -notmatch 'source_mode') { throw ('Expected a validation error in the desktop status box: ' + $status.Text) }

            foreach ($kind in @('csv','tsv','json')) {
                $destination = Join-Path $directory ('sample.' + $kind)
                Invoke-CueCli @('export', $example, '--format', $kind, '--output', $destination) | Out-Null
                if (-not (Test-Path -LiteralPath $destination -PathType Leaf)) { throw ('No ' + $kind + ' export file.') }
                $value = [IO.File]::ReadAllText($destination)
                if ($value -notmatch 'S01' -or $value -notmatch 'S03') { throw ('Missing cues in ' + $kind + ' export.') }
            }
        } catch { $script:smokeFailure = $_.Exception.Message }
        finally {
            if (Test-Path -LiteralPath $directory) { [IO.Directory]::Delete($directory, $true) }
            $form.Close()
        }
    })
}
try { [void]$form.ShowDialog() } finally { $form.Dispose() }
if ($SmokeTest) {
    if ($script:smokeFailure) { throw $script:smokeFailure }
    if (-not $script:smokeRan) { throw 'Windows smoke test did not reach the form.' }
    Write-Output 'Windows WinForms smoke passed: form opened, Validate button worked, CSV/TSV/JSON exports checked.'
}
