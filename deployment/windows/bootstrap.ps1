#requires -Version 5.1
<#
.SYNOPSIS
Checks a Windows workstation; installs only explicitly selected agents with -Mode Install.
.EXAMPLE
.\bootstrap.ps1 -Agents Codex,Claude -Mode Check
.EXAMPLE
.\bootstrap.ps1 -Agents Codex -CodexPlugin -Mode Install -WhatIf
#>
[CmdletBinding(SupportsShouldProcess)]
param(
    [ValidateSet('Check', 'Install', 'Verify')][string]$Mode = 'Check',
    [ValidateSet('Codex', 'Claude', 'Antigravity')][string[]]$Agents = @(),
    [switch]$CodexPlugin,
    [switch]$UpdateCore,
    [switch]$Json
)

$script:RepoRoot = [IO.Path]::GetFullPath((Join-Path $PSScriptRoot '../..'))
# Normalized SHA-256 fingerprints of independently verified previous distributions.
# Verified 0.8.3 and 0.9.203 Worker Cores.
$script:PreviousCoreHashes = @(
    'D449AE98AF145C42849ACAC9FDA4A1152E7BED27EA0959B180E4A32D5958F206'
    '7198202E4C2BB9DB02A462FB0EC67714E4B6039DA640D2719AFE74C3C746460B'
)

function Get-UserPaths {
    if (-not $env:USERPROFILE -or -not $env:LOCALAPPDATA) { throw 'Windows user profile is unavailable.' }
    $codexDir = if ($env:CODEX_HOME) { $env:CODEX_HOME } else { Join-Path $env:USERPROFILE '.codex' }
    $claudeDir = if ($env:CLAUDE_CONFIG_DIR) { $env:CLAUDE_CONFIG_DIR } else { Join-Path $env:USERPROFILE '.claude' }
    foreach ($directory in @($codexDir, $claudeDir)) {
        if (-not [IO.Path]::IsPathRooted($directory)) { throw 'Instruction home overrides must be absolute paths.' }
    }
    $aiewsHome = if ($env:AIEWS_HOME) { $env:AIEWS_HOME } else { Join-Path $env:USERPROFILE '.aiews' }
    $protected = @(@{ Path = $aiewsHome; Store = $false })
    if ($env:AIEWS_MEMORY_DB) { $protected += @{ Path = (Split-Path -Parent $env:AIEWS_MEMORY_DB); Store = $true } }
    foreach ($directory in @($codexDir, $claudeDir)) {
        $full = [IO.Path]::GetFullPath($directory).TrimEnd('\', '/')
        foreach ($item in $protected) {
            $legacy = [IO.Path]::GetFullPath($item.Path).TrimEnd('\', '/')
            $inside = $full.Equals($legacy, 'OrdinalIgnoreCase') -or $full.StartsWith($legacy + '\', 'OrdinalIgnoreCase')
            $holds = $item.Store -and $legacy.StartsWith($full + '\', 'OrdinalIgnoreCase')
            if ($inside -or $holds) {
                throw "An agent home overlaps $legacy (the AIEWS home or the folder of AIEWS_MEMORY_DB), which stays read-only. Nothing was written."
            }
        }
    }
    @{
        Profile = $env:USERPROFILE
        Local = $env:LOCALAPPDATA
        Codex = $codexDir
        Claude = $claudeDir
        Antigravity = Join-Path $env:USERPROFILE '.gemini/config'
    }
}

function Find-Tool([string]$Name) {
    $paths = Get-UserPaths
    $specs = @{
        Git = @{ Command = 'git'; Hint = "$env:ProgramFiles/Git/cmd/git.exe" }
        Orca = @{ Command = 'orca'; Hint = "$($paths.Local)/Programs/orca/resources/bin/orca.exe" }
        Codex = @{ Command = 'codex'; Hint = "$($paths.Local)/Programs/OpenAI/Codex/bin/codex.exe" }
        Claude = @{ Command = 'claude'; Hint = "$($paths.Profile)/.local/bin/claude.exe" }
        Antigravity = @{ Command = 'agy'; Hint = "$($paths.Local)/agy/bin/agy.exe" }
        Python = @{ Command = 'python'; Hint = '' }
    }
    if ($Name -eq 'Orca' -and $env:ORCA_CLI_COMMAND) { return $env:ORCA_CLI_COMMAND }
    if ($Name -eq 'Orca' -and $env:ORCA_DEV_REPO_ROOT) {
        $command = Get-Command orca-dev -CommandType Application,ExternalScript -ErrorAction SilentlyContinue | Select-Object -First 1
        if ($command) { return $command.Source }
        return $null
    }
    $spec = $specs[$Name]
    $command = Get-Command $spec.Command -CommandType Application,ExternalScript -ErrorAction SilentlyContinue | Select-Object -First 1
    if ($command) { return $command.Source }
    if ($spec.Hint -and (Test-Path -LiteralPath $spec.Hint -PathType Leaf)) { return [IO.Path]::GetFullPath($spec.Hint) }
    return $null
}

function Invoke-Tool([string]$Executable, [string[]]$Arguments) {
    # Do not print arbitrary CLI output: account metadata and configuration can be sensitive.
    $savedPreference = $ErrorActionPreference
    try {
        $ErrorActionPreference = 'Continue'
        $output = & $Executable @Arguments 2>&1 | Out-String
        $code = $LASTEXITCODE
        [pscustomobject]@{ Code = $code; Text = $output.Trim() }
    } finally { $ErrorActionPreference = $savedPreference }
}

function Get-NormalizedText([string]$Path) {
    ([IO.File]::ReadAllText($Path).TrimStart([char]0xfeff) -replace "`r`n", "`n" -replace "`r", "`n").TrimEnd([char]10)
}

function Get-CoreHash([string]$Text) {
    $normalized = ($Text.TrimStart([char]0xfeff) -replace "`r`n", "`n" -replace "`r", "`n").TrimEnd([char]10)
    $sha = [Security.Cryptography.SHA256]::Create()
    try { ([BitConverter]::ToString($sha.ComputeHash([Text.Encoding]::UTF8.GetBytes($normalized)))).Replace('-', '') }
    finally { $sha.Dispose() }
}

function Get-CoreState([string]$Source, [string]$Destination) {
    if (-not (Test-Path -LiteralPath $Destination)) { return 'MISSING' }
    if (-not (Test-Path -LiteralPath $Destination -PathType Leaf)) { return 'CONFLICT' }
    if ((Get-NormalizedText $Source) -ceq (Get-NormalizedText $Destination)) { return 'PASS' }
    if ((Get-CoreHash ([IO.File]::ReadAllText($Destination))) -in $script:PreviousCoreHashes) { return 'UPDATE_AVAILABLE' }
    return 'CONFLICT'
}

function Replace-CoreFile([string]$Stage, [string]$Destination) {
    [IO.File]::Replace($Stage, $Destination, [NullString]::Value)
}

function Update-Core([string]$Source, [string]$Destination) {
    Assert-PlainPath $Destination
    $backup = $Destination + '.aiws-backup'
    if (Test-Path -LiteralPath $backup) { throw 'Backup already exists; inspect it before updating.' }
    $stage = $Destination + '.aiws-' + [guid]::NewGuid().ToString('N') + '.tmp'
    $lock = $null
    try {
        $bytes = [IO.File]::ReadAllBytes($Source)
        $stageStream = [IO.File]::Open($stage, [IO.FileMode]::CreateNew, [IO.FileAccess]::Write, [IO.FileShare]::None)
        try { $stageStream.Write($bytes, 0, $bytes.Length); $stageStream.Flush($true) } finally { $stageStream.Dispose() }
        # Deny concurrent readers and writers while allowing the atomic replacement.
        $lock = [IO.File]::Open($Destination, [IO.FileMode]::Open, [IO.FileAccess]::Read, [IO.FileShare]::Delete)
        $reader = [IO.StreamReader]::new($lock, [Text.Encoding]::UTF8, $true, 1024, $true)
        try { $oldHash = Get-CoreHash ($reader.ReadToEnd()) } finally { $reader.Dispose() }
        if ($oldHash -notin $script:PreviousCoreHashes) { throw 'Installed Core changed or is not a verified previous version.' }
        $lock.Position = 0
        $backupStream = [IO.File]::Open($backup, [IO.FileMode]::CreateNew, [IO.FileAccess]::Write, [IO.FileShare]::None)
        try { $lock.CopyTo($backupStream); $backupStream.Flush($true) } finally { $backupStream.Dispose() }
        Replace-CoreFile $stage $Destination
        $lock.Dispose(); $lock = $null
        if ((Get-CoreHash ([IO.File]::ReadAllText($Destination))) -ne (Get-CoreHash ([IO.File]::ReadAllText($Source)))) {
            throw 'Replacement verification failed; backup retained for manual recovery.'
        }
    } finally {
        if ($lock) { $lock.Dispose() }
        if (Test-Path -LiteralPath $stage) { Remove-Item -LiteralPath $stage -Force }
    }
}

function Assert-PlainPath([string]$Path) {
    $cursor = [IO.Path]::GetFullPath($Path)
    while ($cursor) {
        if (Test-Path -LiteralPath $cursor) {
            if ((Get-Item -LiteralPath $cursor -Force).Attributes -band [IO.FileAttributes]::ReparsePoint) {
                throw 'Destination contains a reparse point; resolve manually.'
            }
        }
        $next = Split-Path -Parent $cursor
        if ($next -eq $cursor) { break }
        $cursor = $next
    }
}

function Install-Core([string]$Source, [string]$Destination) {
    # Never follow a link into another owner, or replace a file created since diagnosis.
    $parent = Split-Path -Parent $Destination
    Assert-PlainPath $parent
    [IO.Directory]::CreateDirectory($parent) | Out-Null
    $stream = [IO.File]::Open($Destination, [IO.FileMode]::CreateNew, [IO.FileAccess]::Write)
    try {
        $bytes = [IO.File]::ReadAllBytes($Source)
        $stream.Write($bytes, 0, $bytes.Length)
    } finally { $stream.Dispose() }
}

function Install-Agent([string]$Name) {
    $urls = @{
        Codex = 'https://releases.openai.com/codex/install.ps1'
        Claude = 'https://claude.ai/install.ps1'
        Antigravity = 'https://antigravity.google/cli/install.ps1'
    }
    $temporary = Join-Path ([IO.Path]::GetTempPath()) ('aiws-install-' + [guid]::NewGuid().ToString('N') + '.ps1')
    try {
        Invoke-WebRequest -UseBasicParsing -Uri $urls[$Name] -OutFile $temporary -TimeoutSec 60 -ErrorAction Stop
        $arguments = @('-NoProfile', '-File', $temporary)
        if ($Name -eq 'Antigravity') { $arguments += @('--skip-aliases', '--skip-path') }
        # Separate process contains vendor exit statements and environment changes. No policy bypass.
        $shell = Join-Path $env:SystemRoot 'System32/WindowsPowerShell/v1.0/powershell.exe'
        $result = Invoke-Tool $shell $arguments
        if ($result.Code -ne 0) { throw 'Official installer failed; use the vendor troubleshooting guide.' }
    } finally {
        if (Test-Path -LiteralPath $temporary) { Remove-Item -LiteralPath $temporary -Force }
    }
}

function Test-PluginFiles([string]$Directory) {
    $manifestPath = Join-Path $Directory 'plugin.json'
    if (-not (Test-Path -LiteralPath $manifestPath -PathType Leaf)) { return $false }
    $canonical = Get-Content -LiteralPath (Join-Path $script:RepoRoot 'distribution/plugin.json') -Raw | ConvertFrom-Json
    $manifest = Get-Content -LiteralPath $manifestPath -Raw | ConvertFrom-Json
    if ($manifest.name -ne $canonical.name -or $manifest.version -ne $canonical.version) { return $false }
    # Only the portable manifest and the builder's presentation-only Codex extension are allowed.
    foreach ($property in $canonical.PSObject.Properties) {
        if (($manifest.($property.Name) | ConvertTo-Json -Depth 5 -Compress) -cne ($property.Value | ConvertTo-Json -Depth 5 -Compress)) { return $false }
    }
    $allowedKeys = @($canonical.PSObject.Properties.Name) + 'extensions'
    if (@($manifest.PSObject.Properties.Name | Where-Object { $_ -notin $allowedKeys }).Count) { return $false }
    if ($manifest.PSObject.Properties['extensions']) {
        if (@($manifest.extensions.PSObject.Properties.Name | Where-Object { $_ -ne 'com.openai' }).Count) { return $false }
        $extension = $manifest.extensions.'com.openai'
        if (@($extension.PSObject.Properties.Name | Where-Object { $_ -ne 'interface' }).Count) { return $false }
        $uiFields = @('displayName', 'shortDescription', 'developerName', 'composerIcon', 'logo', 'brandColor', 'brandColorDark')
        if (@($extension.interface.PSObject.Properties.Name | Where-Object { $_ -notin $uiFields }).Count) { return $false }
    }
    $sources = @(Get-ChildItem -LiteralPath (Join-Path $script:RepoRoot 'skills') -File -Recurse)
    $sources += Get-Item -LiteralPath (Join-Path $script:RepoRoot 'assets/logo.png')
    $expectedPaths = @('plugin.json')
    foreach ($source in $sources) {
        $relative = $source.FullName.Substring($script:RepoRoot.Length + 1)
        $expectedPaths += $relative.Replace('\', '/')
        $target = Join-Path $Directory $relative
        if (-not (Test-Path -LiteralPath $target -PathType Leaf)) { return $false }
        if ((Get-FileHash -LiteralPath $source.FullName).Hash -ne (Get-FileHash -LiteralPath $target).Hash) { return $false }
    }
    $actualPaths = @(Get-ChildItem -LiteralPath $Directory -File -Recurse -Force | ForEach-Object { $_.FullName.Substring(([IO.Path]::GetFullPath($Directory).TrimEnd('\')).Length + 1).Replace('\', '/') })
    if (@(Compare-Object $expectedPaths $actualPaths).Count) { return $false }
    return $true
}

function Get-PluginState([string]$Codex) {
    $reply = Invoke-Tool $Codex @('plugin', 'list', '--json')
    if ($reply.Code -ne 0) { throw [InvalidOperationException]::new('Codex plugin inventory failed or is unsupported.') }
    $inventory = $reply.Text | ConvertFrom-Json
    if ($null -eq $inventory.PSObject.Properties['installed']) { throw [InvalidOperationException]::new('Unrecognized Codex plugin inventory.') }
    # AIEWS still installed: only the setup engine upgrades it (memory copy, retirement, rollback).
    $legacy = @($inventory.installed | Where-Object { $_.pluginId -in @('aiews@aiews-local', 'aiews-continuity@aiews-local') -and $_.installed })
    if ($legacy.Count) { return 'LEGACY' }
    $entries = @($inventory.installed | Where-Object { $_.pluginId -eq 'aiws@aiws-local' -and $_.installed })
    if ($entries.Count -eq 0) {
        if (@($inventory.installed | Where-Object { $_.name -eq 'aiws' -and $_.installed }).Count) { return 'CONFLICT' }
        return 'MISSING'
    }
    if ($entries.Count -ne 1 -or -not $entries[0].enabled) { return 'CONFLICT' }
    $canonical = Get-Content -LiteralPath (Join-Path $script:RepoRoot 'distribution/plugin.json') -Raw | ConvertFrom-Json
    if ($entries[0].version -ne $canonical.version) { return 'CONFLICT' }
    $paths = Get-UserPaths
    $cache = Join-Path $paths.Codex 'plugins/cache/aiws-local/aiws'
    foreach ($version in @($entries[0].version, 'local') | Select-Object -Unique) {
        if ($version -and (Test-PluginFiles (Join-Path $cache $version))) { return 'PASS' }
    }
    return 'CONFLICT'
}

function Install-Plugin([string]$Codex) {
    $root = Join-Path $script:RepoRoot 'dist/codex'
    Assert-PlainPath $root
    $reply = Invoke-Tool $Codex @('plugin', 'marketplace', 'list', '--json')
    if ($reply.Code -ne 0) { throw [InvalidOperationException]::new('Codex marketplace inventory failed or is unsupported.') }
    $inventory = $reply.Text | ConvertFrom-Json
    if ($null -eq $inventory.PSObject.Properties['marketplaces']) { throw [InvalidOperationException]::new('Unrecognized Codex marketplace inventory.') }
    $existing = @($inventory.marketplaces | Where-Object { $_.name -eq 'aiws-local' })
    if ($existing.Count -gt 0) {
        if ($existing.Count -ne 1 -or [IO.Path]::GetFullPath($existing[0].root).TrimEnd('\') -ine [IO.Path]::GetFullPath($root).TrimEnd('\')) {
            throw [InvalidOperationException]::new('aiws-local already points elsewhere; preserve it and reconcile manually.')
        }
    }
    $package = Join-Path $root 'aiws'
    if (Test-Path -LiteralPath $package) {
        if (-not (Test-PluginFiles $package)) { throw [InvalidOperationException]::new('Existing generated package differs; review before rebuilding.') }
    } else {
        if (Test-Path -LiteralPath (Join-Path $root 'aiws.zip')) { throw [InvalidOperationException]::new('Existing generated archive requires owner review before rebuilding.') }
        if (Test-Path -LiteralPath (Join-Path $root '.aiws.tmp')) { throw [InvalidOperationException]::new('Existing build staging directory requires owner review.') }
        # The existing builder owns package content; do not reimplement it here.
        $python = Find-Tool 'Python'
        if (-not $python) { throw [InvalidOperationException]::new('Python 3.13 is needed only to build the optional Codex plugin. Install it manually.') }
        $check = Invoke-Tool $python @('-B', '-c', 'import sys; assert sys.version_info[:2] == (3, 13)')
        if ($check.Code -ne 0) { throw [InvalidOperationException]::new('Python 3.13 is required by the repository toolchain.') }
        $build = Invoke-Tool $python @('-B', (Join-Path $script:RepoRoot 'tools/build_codex_plugin.py'))
        if ($build.Code -ne 0 -or -not (Test-PluginFiles $package)) { throw [InvalidOperationException]::new('Canonical plugin build failed verification.') }
    }
    $catalogPath = Join-Path $root '.agents/plugins/marketplace.json'
    if (Test-Path -LiteralPath $catalogPath) {
        $catalog = Get-Content -LiteralPath $catalogPath -Raw | ConvertFrom-Json
        $plugins = @($catalog.plugins)
        if ($catalog.name -ne 'aiws-local' -or $plugins.Count -ne 1 -or $plugins[0].name -ne 'aiws' -or
            $plugins[0].source.source -ne 'local' -or $plugins[0].source.path -ne './aiws') {
            throw [InvalidOperationException]::new('Existing marketplace catalog differs; preserve it and reconcile manually.')
        }
    } else {
        $catalog = @{
            name = 'aiws-local'; interface = @{ displayName = 'AIWS local' }
            plugins = @(@{ name = 'aiws'; source = @{ source = 'local'; path = './aiws' }
                policy = @{ installation = 'AVAILABLE'; authentication = 'ON_INSTALL' }; category = 'Productivity' })
        }
        [IO.Directory]::CreateDirectory((Split-Path -Parent $catalogPath)) | Out-Null
        $stream = [IO.File]::Open($catalogPath, [IO.FileMode]::CreateNew, [IO.FileAccess]::Write)
        try {
            $bytes = [Text.Encoding]::UTF8.GetBytes(($catalog | ConvertTo-Json -Depth 6))
            $stream.Write($bytes, 0, $bytes.Length)
        } finally { $stream.Dispose() }
    }
    if ($existing.Count -eq 0) {
        $added = Invoke-Tool $Codex @('plugin', 'marketplace', 'add', $root, '--json')
        if ($added.Code -ne 0) { throw [InvalidOperationException]::new('Supported marketplace registration failed.') }
    }
    $installed = Invoke-Tool $Codex @('plugin', 'add', 'aiws@aiws-local', '--json')
    if ($installed.Code -ne 0) { throw [InvalidOperationException]::new('Supported plugin installation failed; complete any account step manually.') }
}

function Invoke-Bootstrap {
    [CmdletBinding(SupportsShouldProcess)]
    param([string]$Mode = 'Check', [string[]]$Agents = @(), [switch]$CodexPlugin, [switch]$UpdateCore)
    $ErrorActionPreference = 'Stop'
    if ($CodexPlugin -and 'Codex' -notin $Agents) { throw '-CodexPlugin requires -Agents Codex.' }
    if ($UpdateCore -and $Mode -ne 'Install') { throw '-UpdateCore requires -Mode Install.' }
    if ($Mode -eq 'Install' -and $Agents.Count -eq 0) { throw 'Select at least one agent explicitly with -Agents.' }
    $paths = Get-UserPaths
    $source = Join-Path $script:RepoRoot 'worker/aiws-worker.md'
    if (-not (Test-Path -LiteralPath $source -PathType Leaf)) { throw 'Run from a complete, reviewed AIWS checkout.' }
    $rows = [Collections.Generic.List[object]]::new()
    if ($Agents.Count -eq 0) {
        $rows.Add([pscustomobject]@{ Component = 'Agent selection'; Status = 'MANUAL'; Evidence = 'No provider selected'; Action = 'Rerun with -Agents Codex, Claude and/or Antigravity.' })
    }
    foreach ($name in @('Git', 'Orca') + @($Agents | Select-Object -Unique)) {
        $tool = Find-Tool $name
        $status = 'MISSING'
        $evidence = 'Executable not found'
        $action = switch ($name) {
            Git { 'Install Git for Windows: https://git-scm.com/install/windows' }
            Orca { 'Install Orca Desktop manually: https://onorca.dev/download' }
            default { 'Use -Mode Install to install the selected agent via its official installer.' }
        }
        if (-not $tool -and $Mode -eq 'Install' -and $name -in $Agents) {
            if ($PSCmdlet.ShouldProcess($name, 'Run official per-user installer (vendor may configure PATH and auto-updates)')) {
                try { Install-Agent $name; $tool = Find-Tool $name }
                catch { $status = 'MANUAL'; $evidence = 'Installer unavailable or failed'; $action = 'Use the official installation guide in README.md; no automatic retry.' }
            }
        }
        if ($tool) {
            try {
                $reply = Invoke-Tool $tool @('--version')
                $version = [regex]::Match($reply.Text, '(?m)(?:^|\s)(\d+\.\d+\.\d+(?:[-+][\w.]+)?)').Groups[1].Value
                if ($reply.Code -ne 0 -or -not $version) { throw 'Version probe failed' }
                $status = 'PASS'; $evidence = "$version | $tool"; $action = ''
            } catch { $status = 'UNKNOWN'; $evidence = 'Executable found; version probe failed'; $action = 'Inspect the existing installation; do not reinstall automatically.' }
        }
        $rows.Add([pscustomobject]@{ Component = $name; Status = $status; Evidence = $evidence; Action = $action })
    }
    foreach ($agent in @($Agents | Select-Object -Unique)) {
        $filename = if ($agent -eq 'Claude') { 'CLAUDE.md' } else { 'AGENTS.md' }
        $target = Join-Path $paths[$agent] $filename
        try {
            $state = Get-CoreState $source $target
            if ($state -eq 'MISSING' -and $Mode -eq 'Install' -and $PSCmdlet.ShouldProcess($target, 'Create canonical Worker Core; never replace existing instructions')) {
                Install-Core $source $target
                $state = Get-CoreState $source $target
            }
            if ($state -eq 'UPDATE_AVAILABLE' -and $UpdateCore -and $PSCmdlet.ShouldProcess($target, 'Update verified Worker Core with retained backup')) {
                Update-Core $source $target
                $state = Get-CoreState $source $target
            }
            $action = ''
            $evidence = $target
            if ($state -eq 'CONFLICT') {
                $evidence += ' | canonical SHA256=' + (Get-FileHash -LiteralPath $source).Hash
                if (Test-Path -LiteralPath $target -PathType Leaf) { $evidence += ' | existing SHA256=' + (Get-FileHash -LiteralPath $target).Hash }
                $action = 'Compare locally with worker/aiws-worker.md; obtain owner consent for a manual merge. No content printed or overwritten.'
            } elseif ($state -eq 'MISSING') { $action = 'Use -Mode Install to create the missing instruction file.' }
            elseif ($state -eq 'UPDATE_AVAILABLE') { $action = 'Use -Mode Install -UpdateCore to update with a retained backup.' }
            $rows.Add([pscustomobject]@{ Component = "Worker Core/$agent"; Status = $state; Evidence = $evidence; Action = $action })
        } catch {
            $rows.Add([pscustomobject]@{ Component = "Worker Core/$agent"; Status = 'UNKNOWN'; Evidence = $target; Action = 'Update or access failed; inspect the target and any .aiws-backup before retrying.' })
        }
    }
    $orca = Find-Tool 'Orca'
    if ($orca) {
        foreach ($guide in @('orchestration', 'orca-cli')) {
            $reply = Invoke-Tool $orca @('skills', 'get', $guide)
            $ok = $reply.Code -eq 0 -and $reply.Text -match ('name:\s*' + [regex]::Escape($guide) + '\s')
            $rows.Add([pscustomobject]@{ Component = "Orca guide/$guide"; Status = $(if ($ok) { 'PASS' } else { 'UNKNOWN' }); Evidence = 'Version-matched bundled guide probe'; Action = $(if ($ok) { '' } else { 'Consult Orca help; this version may not expose the guide.' }) })
        }
        if ($Mode -eq 'Verify') {
            try {
                $reply = Invoke-Tool $orca @('status', '--json')
                if ($reply.Code -ne 0) { throw 'Runtime probe failed' }
                $runtime = $reply.Text | ConvertFrom-Json
                $ready = $runtime.ok -and $runtime.result.runtime.reachable -and $runtime.result.runtime.state -eq 'ready'
                $rows.Add([pscustomobject]@{ Component = 'Orca runtime'; Status = $(if ($ready) { 'PASS' } else { 'UNKNOWN' }); Evidence = 'Runtime readiness probe'; Action = $(if ($ready) { '' } else { 'Open Orca manually or check sandbox access; bootstrap never starts it.' }) })
            } catch { $rows.Add([pscustomobject]@{ Component = 'Orca runtime'; Status = 'UNKNOWN'; Evidence = 'Status unavailable'; Action = 'Check Orca and sandbox access manually.' }) }
        }
    }
    if ($CodexPlugin) {
        try {
            $codex = Find-Tool 'Codex'
            if (-not $codex) { throw 'Codex is unavailable.' }
            $state = Get-PluginState $codex
            if ($state -eq 'MISSING' -and $Mode -eq 'Install' -and $PSCmdlet.ShouldProcess('aiws@aiws-local', 'Build locally if absent, register marketplace and install with Codex CLI')) {
                Install-Plugin $codex
                $state = Get-PluginState $codex
            }
            $action = switch ($state) {
                'PASS' { '' }
                'LEGACY' { 'AIEWS is installed: upgrade with python -B deployment/setup/aiws_setup.py plan, then apply --yes (copies Agent Memory once, retires AIEWS, keeps rollback). Bootstrap never installs AIWS beside it.' }
                default { 'Review disabled/stale plugin or marketplace; use supported Codex UI/CLI with owner consent.' }
            }
            $rows.Add([pscustomobject]@{ Component = 'AIWS Codex plugin'; Status = $(if ($state -eq 'LEGACY') { 'MANUAL' } else { $state }); Evidence = 'CLI enabled state and canonical Skill/logo bytes in installed cache'; Action = $action })
        } catch {
            $detail = if ($_.Exception -is [InvalidOperationException]) { $_.Exception.Message } else { 'Plugin check/install could not complete' }
            $rows.Add([pscustomobject]@{ Component = 'AIWS Codex plugin'; Status = 'UNKNOWN'; Evidence = $detail; Action = 'Check CLI compatibility, Python 3.13 and marketplace ownership using README.md. No automatic retry.' })
        }
    }
    return $rows.ToArray()
}

# Dot-sourcing exposes the same production functions to dependency-free isolated tests.
if ($MyInvocation.InvocationName -ne '.') {
    try {
        if ([Environment]::OSVersion.Platform -ne [PlatformID]::Win32NT) { throw 'This bootstrap supports native Windows only.' }
        $results = @(Invoke-Bootstrap -Mode $Mode -Agents $Agents -CodexPlugin:$CodexPlugin -UpdateCore:$UpdateCore)
        if ($Json) { ConvertTo-Json -InputObject $results -Depth 5 }
        else {
            $results | Format-Table Component, Status, Evidence, Action -Wrap -AutoSize
            Write-Host 'Structural checks only. Login, effective instruction loading and inference/quota require manual verification.'
        }
        if (@($results | Where-Object { $_.Status -ne 'PASS' }).Count) { exit 2 }
        exit 0
    } catch {
        Write-Error 'Bootstrap stopped. Check arguments, Windows user paths and the reviewed checkout; no automatic retry.' -ErrorAction Continue
        exit 1
    }
}
