<#
  qoder-config 同步脚本（Windows PowerShell 5.1+）

  .\sync.ps1 backup                 本机 %USERPROFILE%\.qoder -> 本仓库（skills / memory）
  .\sync.ps1 backup -SkipMemory     仅备份 skills（跳过 memory，避免覆盖仓库脱敏版）
  .\sync.ps1 restore                本仓库 -> 本机 %USERPROFILE%\.qoder（skills / memory）
  .\sync.ps1 restore -SkipMemory    仅恢复 skills

  说明：
  - 本仓库专注当前工作机 Qoder 专属 skills 与 memory。
  - 纯个人跨工具通用 Skill（如 obsidian-knowledge-distiller）由独立私有仓 personal-agent-skills 管理，
    本脚本会自动跳过 hallmark、obsidian-knowledge-distiller 以及所有 Junction/符号链接目录，防止重复拷贝或破坏软链接。
#>
param(
    [Parameter(Position = 0)]
    [ValidateSet('backup', 'restore')]
    [string]$Mode = 'restore',

    [switch]$SkipMemory
)

$ErrorActionPreference = 'Stop'
$Repo = $PSScriptRoot
$Qoder = Join-Path $env:USERPROFILE '.qoder'
$LocalSkillsDir = Join-Path $Qoder 'skills'

# 动态收集所有软链接/Junction（如 hallmark、obsidian-knowledge-distiller 及未来 personal-agent-skills 纳管的技能）
$excludeSkills = @('hallmark', 'obsidian-knowledge-distiller')
if (Test-Path $LocalSkillsDir) {
    $linkDirs = @(Get-ChildItem -Path $LocalSkillsDir -Force -Directory -ErrorAction SilentlyContinue | Where-Object { $_.LinkType } | Select-Object -ExpandProperty Name)
    foreach ($ld in $linkDirs) {
        if ($excludeSkills -notcontains $ld) {
            $excludeSkills += $ld
        }
    }
}

$pairs = @(
    @{ Name = 'skills'; RepoDir = Join-Path $Repo 'skills'; LocalDir = $LocalSkillsDir; Exclude = $excludeSkills }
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

    New-Item -ItemType Directory -Force -Path $to | Out-Null
    $rcArgs = @($from, $to, '/E', '/NFL', '/NDL', '/NJH', '/NJS', '/NP')
    if ($p.Exclude.Count -gt 0) {
        $rcArgs += '/XD'
        $rcArgs += $p.Exclude
    }
    & robocopy @rcArgs | Out-Null
    if ($LASTEXITCODE -ge 8) {
        throw "robocopy failed for $($p.Name) (exit $LASTEXITCODE)"
    }
    Write-Host "ok  $Mode  $from -> $to"
}
