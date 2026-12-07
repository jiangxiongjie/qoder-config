<#
  qoder-config 同步脚本（Windows PowerShell 5.1+）

  .\sync.ps1 backup    本机 %USERPROFILE%\.qoder -> 本仓库
  .\sync.ps1 restore   本仓库 -> 本机 %USERPROFILE%\.qoder

  只同步 skills / memory。跳过 hallmark（它是指向 ~/.agents/skills 的符号链接）。
#>
param(
    [Parameter(Position = 0)]
    [ValidateSet('backup', 'restore')]
    [string]$Mode = 'restore'
)

$ErrorActionPreference = 'Stop'
$Repo = $PSScriptRoot
$Qoder = Join-Path $env:USERPROFILE '.qoder'

$pairs = @(
    @{ Name = 'skills'; RepoDir = Join-Path $Repo 'skills'; LocalDir = Join-Path $Qoder 'skills' },
    @{ Name = 'memory'; RepoDir = Join-Path $Repo 'memory'; LocalDir = Join-Path $Qoder 'memory' }
)

foreach ($p in $pairs) {
    if ($Mode -eq 'backup') { $from = $p.LocalDir; $to = $p.RepoDir }
    else { $from = $p.RepoDir; $to = $p.LocalDir }

    if (-not (Test-Path $from)) {
        Write-Warning "skip $($p.Name): $from not found"
        continue
    }

    New-Item -ItemType Directory -Force -Path $to | Out-Null
    robocopy $from $to /E /XD hallmark /NFL /NDL /NJH /NJS /NP | Out-Null
    if ($LASTEXITCODE -ge 8) {
        throw "robocopy failed for $($p.Name) (exit $LASTEXITCODE)"
    }
    Write-Host "ok  $Mode  $from -> $to"
}
