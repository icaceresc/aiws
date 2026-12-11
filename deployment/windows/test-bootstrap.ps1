#requires -Version 5.1
# Isolated scenarios: no network, real installers, credentials or personal config writes.
$ErrorActionPreference = 'Stop'
. (Join-Path $PSScriptRoot 'bootstrap.ps1')
$productionPaths = ${function:Get-UserPaths}
$productionInstaller = ${function:Install-Agent}
$productionPluginInstall = ${function:Install-Plugin}
$productionCoreReplace = ${function:Replace-CoreFile}

function Assert([bool]$Condition, [string]$Message) {
    if (-not $Condition) { throw "FAIL: $Message" }
    $script:Assertions++
}
function Row($Rows, [string]$Name) { $Rows | Where-Object { $_.Component -eq $Name } | Select-Object -First 1 }

# Keep fixture paths short for Windows PowerShell 5.1 in nested worktrees.
$testRoot = Join-Path $script:RepoRoot ('scratch/t-' + [guid]::NewGuid().ToString('N').Substring(0, 12))
$script:Assertions = 0
$script:Case = 0
function Reset-Scenario {
    $script:Case++
    $profilePath = Join-Path $testRoot "user $script:Case"
    $script:FixturePaths = @{
        Profile = $profilePath; Local = Join-Path $profilePath 'AppData/Local'
        Codex = Join-Path $profilePath 'custom codex'; Claude = Join-Path $profilePath 'custom claude'
        Antigravity = Join-Path $profilePath '.gemini/config'
    }
    $script:Tools = @{}
    $script:InstallCalls = @()
    $script:PluginInstalls = 0
    $script:PluginInstalled = $false
    $script:PluginEnabled = $true
    $script:RuntimeReady = $true
    $script:ProbeFails = $false
    $script:InventoryFails = $false
    $script:InventoryMalformed = $false
}
function Get-UserPaths { $script:FixturePaths }
function Find-Tool([string]$Name) { $script:Tools[$Name] }
function Install-Agent([string]$Name) {
    $script:InstallCalls += $Name
    $script:Tools[$Name] = "fake-$Name"
}
function Invoke-Tool([string]$Executable, [string[]]$Arguments) {
    $text = ''
    $code = 0
    if ($Arguments[0] -eq '--version') {
        if ($script:ProbeFails) { $code = 1; $text = 'private diagnostic: must never appear' }
        else { $text = 'tool 1.4.230' }
    } elseif ($Arguments[0] -eq 'skills') { $text = "---`nname: $($Arguments[2])`n---`n" }
    elseif ($Arguments[0] -eq 'status') {
        $text = @{ ok = $true; result = @{ runtime = @{ reachable = $script:RuntimeReady; state = $(if ($script:RuntimeReady) { 'ready' } else { 'not_running' }) } } } | ConvertTo-Json -Depth 5
    } elseif ($Arguments[0] -eq 'plugin' -and $Arguments[1] -eq 'list') {
        if ($script:InventoryFails) { return [pscustomobject]@{ Code = 1; Text = 'unsupported command' } }
        if ($script:InventoryMalformed) { return [pscustomobject]@{ Code = 0; Text = '{}' } }
        $entries = @()
        if ($script:PluginInstalled) {
            $version = (Get-Content (Join-Path $script:RepoRoot 'distribution/plugin.json') -Raw | ConvertFrom-Json).version
            $entries = @(@{ pluginId = 'aiws@aiws-local'; installed = $true; enabled = $script:PluginEnabled; version = $version })
        }
        $text = @{ installed = $entries; available = @() } | ConvertTo-Json -Depth 5
    } else { throw "Unexpected simulated command: $Executable $Arguments" }
    [pscustomobject]@{ Code = $code; Text = $text }
}
function Install-Plugin([string]$Codex) { $script:PluginInstalls++; $script:PluginInstalled = $true }

try {
    $actualPaths = & $productionPaths
    Assert ([IO.Path]::IsPathRooted($actualPaths.Codex)) 'Actual Codex home resolves to an absolute path'
    Assert ($actualPaths.Antigravity -eq (Join-Path $env:USERPROFILE '.gemini/config')) 'Actual Antigravity path belongs to the current user'

    Reset-Scenario
    $rows = @(Invoke-Bootstrap -Agents Codex)
    Assert ((Row $rows 'Codex').Status -eq 'MISSING') 'Clean workstation detects missing selected CLI'
    Assert ((Row $rows 'Orca').Status -eq 'MISSING') 'Clean workstation detects missing Orca'
    Assert (-not (Test-Path $FixturePaths.Profile)) 'Check creates no user directories'
    Assert ($InstallCalls.Count -eq 0) 'Check invokes no installer'

    # A 0.9 install (an AIEWS home) stops Install before anything is written; Check still reports.
    Reset-Scenario
    $Tools.Claude = 'fake-Claude'
    $savedAiewsHome = $env:AIEWS_HOME; $env:AIEWS_HOME = $null
    New-Item -ItemType Directory -Force -Path (Join-Path $FixturePaths.Profile '.aiews') | Out-Null
    $refused = $false
    try { Invoke-Bootstrap -Mode Install -Agents Claude | Out-Null } catch { $refused = $_.Exception.Message -match 'upgrade-from-0.9' }
    Assert $refused 'Install stops on an AIEWS home and names the upgrade runbook'
    Assert (-not (Test-Path $FixturePaths.Claude)) 'The refused install wrote nothing'
    Assert (@(Invoke-Bootstrap -Agents Claude).Count -gt 0) 'Check still reports with an AIEWS home present'
    # The variable names the home: a folder there stops Install, the default folder no longer matters.
    Remove-Item -LiteralPath (Join-Path $FixturePaths.Profile '.aiews') -Recurse -Force
    $env:AIEWS_HOME = Join-Path $FixturePaths.Profile 'elsewhere'
    New-Item -ItemType Directory -Force -Path $env:AIEWS_HOME | Out-Null
    $refused = $false
    try { Invoke-Bootstrap -Mode Install -Agents Claude | Out-Null } catch { $refused = $_.Exception.Message -match 'upgrade-from-0.9' }
    Assert $refused 'Install stops on the folder AIEWS_HOME names'
    # Review finding: any entry at the AIEWS home counts, whatever it is: a file, a junction, or a junction whose
    # target is gone; the refused install writes nothing and runs no installer, and nothing is written through it.
    $linkTarget = Join-Path $FixturePaths.Profile 'old aiews'
    function Test-RefusedInstall([string]$Label) {
        $script:InstallCalls = @()
        $refused = $false
        try { Invoke-Bootstrap -Mode Install -Agents Claude | Out-Null } catch { $refused = $_.Exception.Message -match 'upgrade-from-0.9' }
        Assert $refused "Install stops on an AIEWS home that is $Label"
        Assert (-not (Test-Path $FixturePaths.Claude) -and $InstallCalls.Count -eq 0) "Install stopped on $Label writes and runs nothing"
    }
    function New-Junction([string]$Link, [string]$Target) {
        New-Item -ItemType Directory -Force -Path $Target | Out-Null
        cmd /c mklink /J "$Link" "$Target" | Out-Null
        Assert ($LASTEXITCODE -eq 0) "Junction $Link created"
    }
    Remove-Item -LiteralPath $env:AIEWS_HOME -Recurse -Force
    New-Item -ItemType File -Path $env:AIEWS_HOME | Out-Null
    Test-RefusedInstall 'a file named by AIEWS_HOME'
    Remove-Item -LiteralPath $env:AIEWS_HOME -Force
    New-Junction $env:AIEWS_HOME $linkTarget
    Test-RefusedInstall 'a junction named by AIEWS_HOME'
    Remove-Item -LiteralPath $linkTarget -Recurse -Force
    Test-RefusedInstall 'a junction named by AIEWS_HOME whose target is gone'
    cmd /c rmdir "$env:AIEWS_HOME" | Out-Null
    $env:AIEWS_HOME = $null
    $defaultHome = Join-Path $FixturePaths.Profile '.aiews'
    New-Junction $defaultHome $linkTarget
    Test-RefusedInstall 'the default .aiews as a junction'
    Assert (@(Get-ChildItem -LiteralPath $linkTarget -Force).Count -eq 0) 'Nothing was written through the junction'
    cmd /c rmdir "$defaultHome" | Out-Null
    $env:AIEWS_HOME = $savedAiewsHome

    # Partially configured: only missing selected agents are installed; Git/Orca stay manual.
    Reset-Scenario
    $Tools.Claude = 'fake-Claude'
    $rows = @(Invoke-Bootstrap -Mode Install -Agents Claude,Antigravity)
    Assert ($InstallCalls.Count -eq 1 -and $InstallCalls[0] -eq 'Antigravity') 'Partial setup installs only the missing selected agent'
    Assert ((Row $rows 'Worker Core/Claude').Status -eq 'PASS') 'Worker Core created in custom user path with spaces'
    Assert ((Row $rows 'Worker Core/Antigravity').Status -eq 'PASS') 'Antigravity uses its native instruction path'
    Assert ((Row $rows 'Orca').Action -match 'manually') 'Manual dependency has actionable instructions'
    Assert (-not (Test-Path $FixturePaths.Codex)) 'Unselected provider is untouched'

    # Already configured and repeated installation: preserve exact bytes and timestamps.
    $Tools.Git = 'fake-Git'; $Tools.Orca = 'fake-Orca'
    $personal = Join-Path $FixturePaths.Claude 'settings.json'
    [IO.File]::WriteAllText($personal, '{"personal":"preserve"}')
    $corePath = Join-Path $FixturePaths.Claude 'CLAUDE.md'
    $coreHash = (Get-FileHash $corePath).Hash
    $modified = (Get-Item $corePath).LastWriteTimeUtc
    $settingsHash = (Get-FileHash $personal).Hash
    $rows = @(Invoke-Bootstrap -Mode Install -Agents Claude,Antigravity)
    Assert (@($rows | Where-Object Status -ne 'PASS').Count -eq 0) 'Configured workstation passes structural checks'
    Assert ($InstallCalls.Count -eq 1) 'Second install does not call installers again'
    Assert ((Get-FileHash $corePath).Hash -eq $coreHash -and (Get-Item $corePath).LastWriteTimeUtc -eq $modified) 'Second execution preserves Worker Core bytes and timestamp'
    Assert ((Get-FileHash $personal).Hash -eq $settingsHash) 'Personal configuration is preserved'

    # Line-ending differences are equivalent, and never rewritten.
    $canonical = Get-NormalizedText (Join-Path $script:RepoRoot 'worker/aiws-worker.md')
    [IO.File]::WriteAllText($corePath, $canonical + "`n", [Text.UTF8Encoding]::new($false))
    $lfHash = (Get-FileHash $corePath).Hash
    $rows = @(Invoke-Bootstrap -Mode Install -Agents Claude)
    Assert ((Row $rows 'Worker Core/Claude').Status -eq 'PASS') 'LF/CRLF equivalence is accepted'
    Assert ((Get-FileHash $corePath).Hash -eq $lfHash) 'Equivalent formatting is preserved'
    [IO.File]::WriteAllText($corePath, $canonical + "`n`n", [Text.UTF8Encoding]::new($false))
    Assert ((Get-CoreState (Join-Path $script:RepoRoot 'worker/aiws-worker.md') $corePath) -eq 'PASS') 'Trailing newlines are normalized'
    [IO.File]::WriteAllText($corePath, ($canonical -replace "`n", "`r"), [Text.UTF8Encoding]::new($false))
    Assert ((Get-CoreState (Join-Path $script:RepoRoot 'worker/aiws-worker.md') $corePath) -eq 'PASS') 'Lone CR is normalized'

    # Incompatible instructions: hashes identify the difference without exposing contents.
    [IO.File]::WriteAllText($corePath, 'personal private instruction fixture')
    $conflictHash = (Get-FileHash $corePath).Hash
    $rows = @(Invoke-Bootstrap -Mode Install -Agents Claude)
    Assert ((Row $rows 'Worker Core/Claude').Status -eq 'CONFLICT') 'Existing instructions cause a conflict'
    Assert ((Get-FileHash $corePath).Hash -eq $conflictHash) 'Conflict never overwrites instructions'
    Assert (($rows | ConvertTo-Json) -notmatch 'personal private instruction fixture') 'Instructions are never printed'
    $denied = $false
    try { Install-Core (Join-Path $script:RepoRoot 'worker/aiws-worker.md') $corePath } catch { $denied = $true }
    Assert ($denied -and (Get-FileHash $corePath).Hash -eq $conflictHash) 'CreateNew also protects files created after diagnosis'

    # The 0.8.3 release is the only real prior version admitted here.
    Assert ('D449AE98AF145C42849ACAC9FDA4A1152E7BED27EA0959B180E4A32D5958F206' -in $script:PreviousCoreHashes) 'Verified 0.8.3 Core is trusted for update'
    Assert ('7198202E4C2BB9DB02A462FB0EC67714E4B6039DA640D2719AFE74C3C746460B' -in $script:PreviousCoreHashes) 'Verified 0.9.203 Core is trusted for update'
    # A synthetic prior distribution exercises the failure paths independently.
    $previous = 'synthetic prior official core fixture'
    $script:PreviousCoreHashes = @(Get-CoreHash $previous)
    [IO.File]::WriteAllText($corePath, $previous)
    $adapter = Join-Path $FixturePaths.Claude 'environment_adapter.md'
    [IO.File]::WriteAllText($adapter, 'personal adapter')
    $rows = @(Invoke-Bootstrap -Mode Install -Agents Claude)
    Assert ((Row $rows 'Worker Core/Claude').Status -eq 'UPDATE_AVAILABLE') 'Known prior version is not updated without explicit opt-in'
    $rows = @(Invoke-Bootstrap -Mode Install -Agents Claude -UpdateCore)
    Assert ((Row $rows 'Worker Core/Claude').Status -eq 'PASS') 'Explicit update installs current Core'
    Assert ([IO.File]::ReadAllText($corePath + '.aiws-backup') -eq $previous) 'Backup preserves exact previous bytes'
    Assert ([IO.File]::ReadAllText($adapter) -eq 'personal adapter') 'Environment adapter is untouched'
    $updatedHash = (Get-FileHash $corePath).Hash
    $rows = @(Invoke-Bootstrap -Mode Install -Agents Claude -UpdateCore)
    Assert ((Row $rows 'Worker Core/Claude').Status -eq 'PASS' -and (Get-FileHash $corePath).Hash -eq $updatedHash) 'Repeated update is idempotent'

    [IO.File]::WriteAllText($corePath, $previous)
    $rows = @(Invoke-Bootstrap -Mode Install -Agents Claude -UpdateCore)
    Assert ((Row $rows 'Worker Core/Claude').Status -eq 'UNKNOWN' -and [IO.File]::ReadAllText($corePath) -eq $previous) 'Existing backup blocks substitution and preserves target'
    Remove-Item -LiteralPath ($corePath + '.aiws-backup')
    $held = [IO.File]::Open($corePath, [IO.FileMode]::Open, [IO.FileAccess]::ReadWrite, [IO.FileShare]::None)
    try {
        $denied = $false
        try { Update-Core (Join-Path $script:RepoRoot 'worker/aiws-worker.md') $corePath } catch { $denied = $true }
        Assert $denied 'Concurrent exclusive access blocks update'
    } finally { $held.Dispose() }
    Assert ([IO.File]::ReadAllText($corePath) -eq $previous -and -not (Test-Path ($corePath + '.aiws-backup'))) 'Failed substitution leaves original intact'
    function Replace-CoreFile([string]$Stage, [string]$Destination) { throw 'simulated replacement failure' }
    try {
        $rows = @(Invoke-Bootstrap -Mode Install -Agents Claude -UpdateCore)
        Assert ((Row $rows 'Worker Core/Claude').Status -eq 'UNKNOWN') 'Replacement failure is reported'
        Assert ([IO.File]::ReadAllText($corePath) -eq $previous -and [IO.File]::ReadAllText($corePath + '.aiws-backup') -eq $previous) 'Replacement failure preserves original and backup for recovery'
    } finally { ${function:Replace-CoreFile} = $productionCoreReplace }
    Remove-Item -LiteralPath ($corePath + '.aiws-backup')
    function Replace-CoreFile([string]$Stage, [string]$Destination) {
        & $productionCoreReplace $Stage $Destination
        throw 'simulated interruption after replacement'
    }
    try {
        $rows = @(Invoke-Bootstrap -Mode Install -Agents Claude -UpdateCore)
        Assert ((Row $rows 'Worker Core/Claude').Status -eq 'UNKNOWN' -and [IO.File]::ReadAllText($corePath + '.aiws-backup') -eq $previous) 'Interrupted update reports uncertainty and retains backup'
        [IO.File]::Copy($corePath + '.aiws-backup', $corePath, $true)
        Assert ([IO.File]::ReadAllText($corePath) -eq $previous) 'Backup supports manual recovery in the fixture'
    } finally { ${function:Replace-CoreFile} = $productionCoreReplace }
    Remove-Item -LiteralPath ($corePath + '.aiws-backup')
    [IO.File]::WriteAllText($corePath, 'personal modification')
    $denied = $false
    try { Update-Core (Join-Path $script:RepoRoot 'worker/aiws-worker.md') $corePath } catch { $denied = $true }
    Assert ($denied -and -not (Test-Path ($corePath + '.aiws-backup'))) 'Recheck rejects a target changed since diagnosis'
    $rows = @(Invoke-Bootstrap -Mode Install -Agents Claude -UpdateCore)
    Assert ((Row $rows 'Worker Core/Claude').Status -eq 'CONFLICT' -and [IO.File]::ReadAllText($corePath) -eq 'personal modification') 'Unknown instructions remain untouched even with opt-in'
    $script:PreviousCoreHashes = @()

    Reset-Scenario
    $rows = @(Invoke-Bootstrap -Mode Install -Agents Codex -WhatIf)
    Assert ($InstallCalls.Count -eq 0 -and -not (Test-Path $FixturePaths.Profile)) 'WhatIf prevents software and Worker Core writes'
    $denied = $false
    try { Invoke-Bootstrap -Mode Install | Out-Null } catch { $denied = $true }
    Assert $denied 'Install requires explicit provider selection'
    $denied = $false
    try { Invoke-Bootstrap -Agents Claude -CodexPlugin | Out-Null } catch { $denied = $true }
    Assert $denied 'Plugin requires explicit Codex selection'

    Reset-Scenario
    $Tools.Codex = 'fake-Codex'; $ProbeFails = $true
    $rows = @(Invoke-Bootstrap -Mode Install -Agents Codex)
    Assert ((Row $rows 'Codex').Status -eq 'UNKNOWN') 'Broken existing executable is not classified as absent'
    Assert ($InstallCalls.Count -eq 0) 'Broken installation is not reinstalled'
    Assert (($rows | ConvertTo-Json) -notmatch 'private diagnostic') 'Arbitrary CLI diagnostics are not printed'

    Reset-Scenario
    $Tools.Orca = 'fake-Orca'; $RuntimeReady = $false
    $rows = @(Invoke-Bootstrap -Mode Verify -Agents Claude)
    Assert ((Row $rows 'Orca runtime').Status -eq 'UNKNOWN') 'Stopped or inaccessible runtime remains UNKNOWN'
    Assert ($InstallCalls.Count -eq 0) 'Verify never starts Orca or installs agents'

    # Real package/cache verification using an isolated package built from canonical inputs.
    Reset-Scenario
    $Tools.Codex = 'fake-Codex'; $Tools.Orca = 'fake-Orca'; $Tools.Git = 'fake-Git'
    $version = (Get-Content (Join-Path $script:RepoRoot 'distribution/plugin.json') -Raw | ConvertFrom-Json).version
    $cache = Join-Path $FixturePaths.Codex "plugins/cache/aiws-local/aiws/$version"
    [IO.Directory]::CreateDirectory($cache) | Out-Null
    Copy-Item (Join-Path $script:RepoRoot 'skills') -Destination $cache -Recurse
    [IO.Directory]::CreateDirectory((Join-Path $cache 'assets')) | Out-Null
    Copy-Item (Join-Path $script:RepoRoot 'assets/logo.png') -Destination (Join-Path $cache 'assets/logo.png')
    Copy-Item (Join-Path $script:RepoRoot 'distribution/plugin.json') -Destination (Join-Path $cache 'plugin.json')
    $PluginInstalled = $true
    $rows = @(Invoke-Bootstrap -Mode Install -Agents Codex -CodexPlugin)
    Assert ((Row $rows 'AIWS Codex plugin').Status -eq 'PASS') 'Installed enabled canonical plugin is recognized'
    Assert ($PluginInstalls -eq 0) 'Existing plugin is never reinstalled'
    $PluginEnabled = $false
    $rows = @(Invoke-Bootstrap -Mode Install -Agents Codex -CodexPlugin)
    Assert ((Row $rows 'AIWS Codex plugin').Status -eq 'CONFLICT' -and $PluginInstalls -eq 0) 'Disabled plugin requires owner review'
    $PluginEnabled = $true
    [IO.File]::AppendAllText((Join-Path $cache 'skills/aiws-orchestration/SKILL.md'), 'changed')
    $rows = @(Invoke-Bootstrap -Mode Install -Agents Codex -CodexPlugin)
    Assert ((Row $rows 'AIWS Codex plugin').Status -eq 'CONFLICT' -and $PluginInstalls -eq 0) 'Cache drift requires owner review'
    $InventoryFails = $true
    $rows = @(Invoke-Bootstrap -Mode Install -Agents Codex -CodexPlugin)
    Assert ((Row $rows 'AIWS Codex plugin').Status -eq 'UNKNOWN' -and $PluginInstalls -eq 0) 'Unsupported CLI never triggers blind plugin installation'
    $InventoryFails = $false; $InventoryMalformed = $true
    $rows = @(Invoke-Bootstrap -Mode Install -Agents Codex -CodexPlugin)
    Assert ((Row $rows 'AIWS Codex plugin').Status -eq 'UNKNOWN' -and $PluginInstalls -eq 0) 'Unknown CLI JSON schema is rejected'
    $InventoryMalformed = $false; $PluginInstalled = $false

    # Run the real plugin installation function with simulated native commands, in a fake repo.
    $originalRepo = $script:RepoRoot
    $script:RepoRoot = Join-Path $testRoot 'plugin repo'
    [IO.Directory]::CreateDirectory((Join-Path $script:RepoRoot 'dist/codex')) | Out-Null
    Copy-Item (Join-Path $originalRepo 'skills') -Destination $script:RepoRoot -Recurse
    Copy-Item (Join-Path $originalRepo 'distribution') -Destination $script:RepoRoot -Recurse
    Copy-Item (Join-Path $originalRepo 'assets') -Destination $script:RepoRoot -Recurse
    $package = Join-Path $script:RepoRoot 'dist/codex/aiws'
    [IO.Directory]::CreateDirectory($package) | Out-Null
    Copy-Item (Join-Path $script:RepoRoot 'skills') -Destination $package -Recurse
    [IO.Directory]::CreateDirectory((Join-Path $package 'assets')) | Out-Null
    Copy-Item (Join-Path $script:RepoRoot 'assets/logo.png') -Destination (Join-Path $package 'assets/logo.png')
    Copy-Item (Join-Path $script:RepoRoot 'distribution/plugin.json') -Destination (Join-Path $package 'plugin.json')
    Assert (Test-PluginFiles $package) 'Minimal canonical plugin file set is accepted'
    [IO.File]::WriteAllText((Join-Path $package 'unexpected.txt'), 'unexpected fixture')
    Assert (-not (Test-PluginFiles $package)) 'Unexpected package files are rejected'
    Remove-Item -LiteralPath (Join-Path $package 'unexpected.txt')
    $manifestPath = Join-Path $package 'plugin.json'
    $originalManifest = [IO.File]::ReadAllText($manifestPath)
    $manifest = $originalManifest | ConvertFrom-Json
    $manifest | Add-Member -NotePropertyName mcpServers -NotePropertyValue @{ unexpected = @{} }
    [IO.File]::WriteAllText($manifestPath, ($manifest | ConvertTo-Json -Depth 5))
    Assert (-not (Test-PluginFiles $package)) 'Additional executable manifest surfaces are rejected'
    [IO.File]::WriteAllText($manifestPath, $originalManifest)
    $script:NativeCalls = @()
    $script:MarketplaceRoot = $null
    function Invoke-Tool([string]$Executable, [string[]]$Arguments) {
        $script:NativeCalls += ,$Arguments
        $text = '{}'
        if ($Arguments[1] -eq 'marketplace' -and $Arguments[2] -eq 'list') {
            $items = @()
            if ($script:MarketplaceRoot) { $items = @(@{ name = 'aiws-local'; root = $script:MarketplaceRoot }) }
            $text = @{ marketplaces = $items } | ConvertTo-Json -Depth 4
        }
        [pscustomobject]@{ Code = 0; Text = $text }
    }
    & $productionPluginInstall 'fake-Codex'
    Assert (@($NativeCalls | Where-Object { $_[1] -eq 'marketplace' -and $_[2] -eq 'add' }).Count -eq 1) 'New marketplace uses the supported Codex command'
    Assert (@($NativeCalls | Where-Object { $_[1] -eq 'add' -and $_[2] -eq 'aiws@aiws-local' }).Count -eq 1) 'Plugin uses the supported install command'
    $catalogPath = Join-Path $script:RepoRoot 'dist/codex/.agents/plugins/marketplace.json'
    $catalogHash = (Get-FileHash $catalogPath).Hash
    $catalogTime = (Get-Item $catalogPath).LastWriteTimeUtc
    $MarketplaceRoot = Join-Path $script:RepoRoot 'dist/codex'
    $NativeCalls = @()
    & $productionPluginInstall 'fake-Codex'
    Assert (@($NativeCalls | Where-Object { $_[1] -eq 'marketplace' -and $_[2] -eq 'add' }).Count -eq 0) 'Existing matching marketplace is not registered again'
    Assert ((Get-FileHash $catalogPath).Hash -eq $catalogHash -and (Get-Item $catalogPath).LastWriteTimeUtc -eq $catalogTime) 'Matching marketplace catalog is not rewritten'
    [IO.File]::WriteAllText($catalogPath, '{"name":"personal-catalog","plugins":[]}')
    $personalCatalogHash = (Get-FileHash $catalogPath).Hash
    $denied = $false
    $NativeCalls = @()
    try { & $productionPluginInstall 'fake-Codex' } catch { $denied = $true }
    Assert ($denied -and $NativeCalls.Count -eq 1 -and (Get-FileHash $catalogPath).Hash -eq $personalCatalogHash) 'Conflicting catalog is preserved and never installed'
    $MarketplaceRoot = Join-Path $testRoot 'someone else'
    $denied = $false
    $NativeCalls = @()
    try { & $productionPluginInstall 'fake-Codex' } catch { $denied = $true }
    Assert ($denied -and $NativeCalls.Count -eq 1) 'Different marketplace ownership stops before any mutation'

    # Execute the real installer adapter with a simulated download and child process.
    $script:InstallerCommands = @()
    $script:DownloadedFiles = @()
    function Invoke-WebRequest {
        param([switch]$UseBasicParsing, [string]$Uri, [string]$OutFile, [int]$TimeoutSec, [string]$ErrorAction)
        $script:DownloadedFiles += $OutFile
        [IO.File]::WriteAllText($OutFile, '# inert fixture; never executed')
    }
    function Invoke-Tool([string]$Executable, [string[]]$Arguments) {
        $script:InstallerCommands += [pscustomobject]@{ Executable = $Executable; Arguments = $Arguments }
        [pscustomobject]@{ Code = 0; Text = '' }
    }
    & $productionInstaller 'Antigravity'
    Assert ($InstallerCommands[0].Arguments -contains '--skip-aliases' -and $InstallerCommands[0].Arguments -contains '--skip-path') 'Antigravity adapter passes both preservation flags'
    Assert ($InstallerCommands[0].Arguments -contains '-NoProfile' -and $InstallerCommands[0].Arguments -notcontains '-ExecutionPolicy') 'Installer child does not load profiles or override execution policy'
    Assert (@($DownloadedFiles | Where-Object { Test-Path -LiteralPath $_ }).Count -eq 0) 'Downloaded installer is cleaned up'
    Assert ($InstallerCommands[0].Executable -eq (Join-Path $env:SystemRoot 'System32/WindowsPowerShell/v1.0/powershell.exe')) 'PowerShell 7 hosts still use the supported Windows installer shell'
    function Invoke-Tool([string]$Executable, [string[]]$Arguments) { [pscustomobject]@{ Code = 1; Text = 'private failure fixture' } }
    $denied = $false
    try { & $productionInstaller 'Claude' } catch { $denied = $true }
    Assert ($denied -and @($DownloadedFiles | Where-Object { Test-Path -LiteralPath $_ }).Count -eq 0) 'Installer failure is reported and temporary scripts are still cleaned up'

    $script:RepoRoot = Join-Path $testRoot 'no python repo'
    [IO.Directory]::CreateDirectory($script:RepoRoot) | Out-Null
    $MarketplaceRoot = $null
    function Invoke-Tool([string]$Executable, [string[]]$Arguments) { [pscustomobject]@{ Code = 0; Text = '{"marketplaces":[]}' } }
    $denied = $false
    try { & $productionPluginInstall 'fake-Codex' } catch { $denied = $_.Exception.Message -match 'Python 3.13' }
    Assert ($denied -and -not (Test-Path (Join-Path $script:RepoRoot 'dist'))) 'Missing Python leaves plugin build manual and creates no package'

    Write-Output "PASS: $Assertions assertions; isolated files and simulated native commands; no real software installed."
} finally {
    if ($originalRepo) { $script:RepoRoot = $originalRepo }
    $resolvedRoot = [IO.Path]::GetFullPath($testRoot)
    $scratch = [IO.Path]::GetFullPath((Join-Path $script:RepoRoot 'scratch')) + [IO.Path]::DirectorySeparatorChar
    if ($resolvedRoot.StartsWith($scratch, [StringComparison]::OrdinalIgnoreCase) -and (Test-Path -LiteralPath $resolvedRoot)) {
        Remove-Item -LiteralPath $resolvedRoot -Recurse -Force
    }
}
