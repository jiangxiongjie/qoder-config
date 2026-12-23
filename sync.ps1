<#
  qoder-config 同步脚本（Windows PowerShell 5.1+）

  .\sync.ps1 backup                 本机 -> 本仓库（skills / memory / shared-skills）
  .\sync.ps1 backup -SkipMemory     仅备份 skills 与 shared-skills（跳过 memory，避免覆盖脱敏版）
  .\sync.ps1 restore                本仓库 -> 本机（恢复 skills / memory / shared-skills，并为多工具自动建 Junction）
  .\sync.ps1 restore -SkipMemory    仅恢复 skills 与 shared-skills

  说明：
  - skills/        <-> %USERPROFILE%\.qoder\skills（自动跳过 hallmark 及所有 shared-skills 软链接）
  - memory/        <-> %USERPROFILE%\.qoder\memory
  - shared-skills/ <-> %USERPROFILE%\.agents\skills\<name>（restore 时自动链接到 .qoder/.codex/.claude）
#>
param(
    [Parameter(Position = 0)]
    [ValidateSet('backup', 'restore')]
    [string]$Mode = 'restore',

    [switch]$SkipMemory
)

$ErrorActionPreference = 'Stop'
$Repo = $PSScriptRoot
$HomeDir = $env:USERPROFILE
$Qoder = Join-Path $HomeDir '.qoder'
$AgentsSkills = Join-Path $HomeDir '.agents\skills'
$SharedRepoDir = Join-Path $Repo 'shared-skills'

# 收集所有由 shared-skills 管理的跨工具技能名，防止与 Qoder skills/ 重复拷贝或破坏软链接
$sharedNames = @()
if (Test-Path $SharedRepoDir) {
    $sharedNames = @(Get-ChildItem -Path $SharedRepoDir -Directory | Select-Object -ExpandProperty Name)
}

$excludeQoderSkills = @('hallmark') + $sharedNames

function Invoke-SafeRobocopy {
    param(
        [string]$From,
        [string]$To,
        [string[]]$ExcludeDirs = @()
    )
    New-Item -ItemType Directory -Force -Path $To | Out-Null
    $rcArgs = @($From, $To, '/E', '/NFL', '/NDL', '/NJH', '/NJS', '/NP')
    if ($ExcludeDirs.Count -gt 0) {
        $rcArgs += '/XD'
        $rcArgs += $ExcludeDirs
    }
    & robocopy @rcArgs | Out-Null
    if ($LASTEXITCODE -ge 8) {
        throw "robocopy failed: $From -> $To (exit $LASTEXITCODE)"
    }
}

# 1. 同步 Qoder 专属 skills 与 memory
$pairs = @(
    @{ Name = 'skills'; RepoDir = Join-Path $Repo 'skills'; LocalDir = Join-Path $Qoder 'skills'; Exclude = $excludeQoderSkills }
)
if (-not $SkipMemory) {
    $pairs += @{ Name = 'memory'; RepoDir = Join-Path $Repo 'memory'; LocalDir = Join-Path $Qoder 'memory'; Exclude = @() }
} else {
    Write-Host "skip memory (-SkipMemory)"
}

foreach ($p in $pairs) {
    if ($Mode -eq 'backup') { $from = $p.LocalDir; $to = $p.RepoDir }
    else { $from = $p.RepoDir; $to = $p.LocalDir }

    if (-not (Test-Path $from)) {
        Write-Warning "skip $($p.Name): $from not found"
        continue
    }

    Invoke-SafeRobocopy -From $from -To $to -ExcludeDirs $p.Exclude
    Write-Host "ok  $Mode  $from -> $to"
}

# 2. 同步跨工具共享 shared-skills (<-> %USERPROFILE%\.agents\skills\<name>)
if ($sharedNames.Count -gt 0) {
    $toolSkillRoots = @(
        (Join-Path $HomeDir '.qoder\skills'),
        (Join-Path $HomeDir '.codex\skills'),
        (Join-Path $HomeDir '.claude\skills')
    )

    foreach ($skillName in $sharedNames) {
        $repoSkill = Join-Path $SharedRepoDir $skillName
        $localSkill = Join-Path $AgentsSkills $skillName

        if ($Mode -eq 'backup') {
            if (-not (Test-Path $localSkill)) {
                Write-Warning "skip shared-skill '$skillName': $localSkill not found"
                continue
            }
            Invoke-SafeRobocopy -From $localSkill -To $repoSkill -ExcludeDirs @('__pycache__', '.git')
            Write-Host "ok  backup  $localSkill -> $repoSkill"
        } else {
            Invoke-SafeRobocopy -From $repoSkill -To $localSkill -ExcludeDirs @('__pycache__', '.git')
            Write-Host "ok  restore $repoSkill -> $localSkill"

            foreach ($root in $toolSkillRoots) {
                if (-not (Test-Path $root)) { continue }
                $linkPath = Join-Path $root $skillName
                if (Test-Path $linkPath) {
                    $item = Get-Item $linkPath -Force
                    if ($item.LinkType) {
                        Write-Host "ok  link    $linkPath -> $localSkill (exists)"
                    } else {
                        Write-Warning "skip link $linkPath : non-link directory already exists; remove manually if you want a Junction"
                    }
                } else {
                    New-Item -ItemType Junction -Path $linkPath -Target $localSkill | Out-Null
                    Write-Host "ok  link    $linkPath -> $localSkill"
                }
            }
        }
    }
}
