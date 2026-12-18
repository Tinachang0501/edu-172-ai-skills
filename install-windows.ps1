<#
.SYNOPSIS
  一鍵將「172 款教育 AI 教師技能 (funfun-edu-gem-hub)」安裝至這台電腦的所有 AI Agent 全域目錄。
  支援：Antigravity / Gemini CLI / Claude Code / OpenAI Codex / OpenCode / Cursor / .agents
#>

$ErrorActionPreference = "Stop"
$RepoUrl = "https://github.com/Tinachang0501/edu-172-ai-skills.git"
$HomeDir = $env:USERPROFILE
$CentralDir = Join-Path $HomeDir ".agents\skills\funfun-edu-gem-hub"

Write-Host "==========================================================" -ForegroundColor Cyan
Write-Host "  172 款教育 AI 教師技能 (FunFun Edu Gem Hub) 全域安裝精靈" -ForegroundColor Cyan
Write-Host "==========================================================" -ForegroundColor Cyan

# 1. Determine source directory (local script dir or git clone from GitHub)
$ScriptDir = if ($PSScriptRoot) { $PSScriptRoot } else { "" }
if ($ScriptDir -and (Test-Path (Join-Path $ScriptDir "SKILL.md"))) {
    $SourceDir = $ScriptDir
    Write-Host "[1/3] 使用本地技能套件：$SourceDir" -ForegroundColor Green
} else {
    Write-Host "[1/3] 從 GitHub 雲端下載最新 172 款教育 AI 技能..." -ForegroundColor Yellow
    if (Test-Path $CentralDir) {
        git -C $CentralDir pull --ff-only
    } else {
        New-Item -ItemType Directory -Path (Split-Path $CentralDir) -Force | Out-Null
        git clone $RepoUrl $CentralDir
    }
    $SourceDir = $CentralDir
}

# 2. Sync to ALL AI Agent global skill folders
$TargetRoots = @(
    (Join-Path $HomeDir ".gemini\config\skills\funfun-edu-gem-hub"),
    (Join-Path $HomeDir ".gemini\antigravity\skills\funfun-edu-gem-hub"),
    (Join-Path $HomeDir ".claude\skills\funfun-edu-gem-hub"),
    (Join-Path $HomeDir ".agents\skills\funfun-edu-gem-hub"),
    (Join-Path $HomeDir ".codex\skills\funfun-edu-gem-hub"),
    (Join-Path $HomeDir ".config\opencode\skills\funfun-edu-gem-hub"),
    (Join-Path $HomeDir ".cursor\skills\funfun-edu-gem-hub")
)

Write-Host "`n[2/3] 同步安裝至本機所有 AI 全域技能目錄..." -ForegroundColor Yellow
foreach ($Target in $TargetRoots) {
    $ResolvedSrc = (Resolve-Path $SourceDir).Path
    if ((Test-Path $Target) -and ((Resolve-Path $Target).Path -eq $ResolvedSrc)) {
        Write-Host "  ✓ 已位於目標位置：$Target" -ForegroundColor DarkGreen
        continue
    }
    New-Item -ItemType Directory -Path $Target -Force | Out-Null
    # Copy core skill payload (excluding .git and docs to stay lean)
    foreach ($item in @("SKILL.md", "README.md", "LICENSE", "requirements.txt", "gems", "references", "scripts")) {
        $srcItem = Join-Path $SourceDir $item
        if (Test-Path $srcItem) {
            Copy-Item -Path $srcItem -Destination $Target -Recurse -Force
        }
    }
    Write-Host "  ✓ 已安裝：$Target" -ForegroundColor Green
}

# 3. Register MCP server for Claude Code if available
Write-Host "`n[3/3] 檢查 Python 與 MCP 伺服器環境..." -ForegroundColor Yellow
$McpScript = Join-Path $CentralDir "scripts\mcp_server.py"
if (Get-Command claude -ErrorAction SilentlyContinue) {
    try {
        claude mcp add -s user funfun-edu-gems -e PYTHONIOENCODING=utf-8 -- python "$McpScript" 2>$null | Out-Null
        Write-Host "  ✓ 已註冊 Claude Code 全域 MCP：funfun-edu-gems" -ForegroundColor Green
    } catch {
        Write-Host "  - Claude Code MCP 已存在或略過註冊" -ForegroundColor DarkYellow
    }
}

Write-Host "`n🎉 安裝完成！現在無論在哪個資料夾開啟 Antigravity、Claude Code、Codex、OpenCode 或 Cursor，都可以直接呼喚 172 款教育 AI 技能！" -ForegroundColor Cyan
Write-Host "🌐 雲端圖鑑網頁：https://tinachang0501.github.io/edu-172-ai-skills/" -ForegroundColor Cyan
