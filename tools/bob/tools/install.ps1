# Installs Bob on Windows. Bob is a 64-bit Linux program, so it runs in WSL; this script puts
# the binary inside WSL and adds `bob` commands on the Windows side that call it, and the MCP
# server (tools/mcp/bob-mcp.py) next to them.
# Usage (PowerShell):  irm https://raw.githubusercontent.com/bndrwe/bob/main/tools/install.ps1 | iex
$ErrorActionPreference = 'Stop'
$url = if ($env:BOB_URL) { $env:BOB_URL } else { 'https://github.com/bndrwe/bob/releases/latest/download/bob-linux-x86_64' }
$distUrl = if ($env:BOB_DIST_URL) { $env:BOB_DIST_URL } else { 'https://raw.githubusercontent.com/bndrwe/bob/main/dist/bob-linux-x86_64' }
$skillUrl = if ($env:BOB_SKILL_URL) { $env:BOB_SKILL_URL } else { 'https://raw.githubusercontent.com/bndrwe/bob/main/skills/bob/SKILL.md' }
$mcpUrl = if ($env:BOB_MCP_URL) { $env:BOB_MCP_URL } else { 'https://raw.githubusercontent.com/bndrwe/bob/main/tools/mcp/bob-mcp.py' }

if (-not (Get-Command wsl.exe -ErrorAction SilentlyContinue)) {
    throw 'Bob runs in WSL. Install it with: wsl --install   (then restart and run this again)'
}
wsl.exe -e true
if ($LASTEXITCODE -ne 0) {
    throw 'WSL has no Linux distribution yet. Run: wsl --install -d Ubuntu   (then run this again)'
}

# Download on the Windows side, then copy into the WSL home folder.
$tmp = Join-Path $env:TEMP ("bob-linux-x86_64-$([IO.Path]::GetRandomFileName())")
try {
    try { Invoke-WebRequest -UseBasicParsing -Uri $url -OutFile $tmp }
    catch {
        # Until there is a release, the binary in the repo (dist/, built from main) is used instead.
        Invoke-WebRequest -UseBasicParsing -Uri $distUrl -OutFile $tmp
    }
    $wslHome = (wsl.exe -e sh -c 'cd && pwd').Trim()
    if ($LASTEXITCODE -ne 0 -or -not $wslHome) { throw 'Could not find the home folder inside WSL.' }
    $wslTmp = (wsl.exe -e wslpath -a ($tmp -replace '\\', '/')).Trim()
    if ($LASTEXITCODE -ne 0 -or -not $wslTmp) { throw 'Could not convert the download path for WSL.' }
    $wslBin = "$wslHome/.local/bin"
    wsl.exe -e mkdir -p -- $wslBin
    if ($LASTEXITCODE -ne 0) { throw "Could not create $wslBin inside WSL." }
    wsl.exe -e cp -- $wslTmp "$wslBin/bob"
    if ($LASTEXITCODE -ne 0) { throw "Could not copy Bob into $wslBin inside WSL." }
    wsl.exe -e chmod +x -- "$wslBin/bob"
    if ($LASTEXITCODE -ne 0) { throw "Could not mark $wslBin/bob executable inside WSL." }
} finally {
    Remove-Item $tmp -ErrorAction SilentlyContinue
}

# `bob` for cmd and PowerShell, and for Git Bash (which Claude Code on Windows uses).
# Windows-style path arguments (.\a.pipe, dir\a.pipe, C:\a.pipe, C:/a.pipe) are converted with wslpath.
$bin = if ($env:BOB_DIR) { $env:BOB_DIR } else { Join-Path $env:USERPROFILE '.local\bin' }
New-Item -ItemType Directory -Force -Path $bin | Out-Null
$bobCmd = '@wsl.exe -e sh -c "i=$#; while [ $i -gt 0 ]; do a=$1; shift; case $a in *\\*|[A-Za-z]:/*) p=$(wslpath -u -- \"$a\" 2>/dev/null) && [ -n \"$p\" ] && a=$p;; esac; set -- \"$@\" \"$a\"; i=$((i-1)); done; exec ~/.local/bin/bob \"$@\"" bob %*'
$bobSh = "#!/bin/sh`nexec wsl.exe -e sh -c 'i=`$#; while [ `$i -gt 0 ]; do a=`$1; shift; case `$a in *\\*|[A-Za-z]:/*) p=`$(wslpath -u -- `"`$a`" 2>/dev/null) && [ -n `"`$p`" ] && a=`$p;; esac; set -- `"`$@`" `"`$a`"; i=`$((i-1)); done; exec ~/.local/bin/bob `"`$@`"' bob `"`$@`"`n"
Set-Content -Encoding ascii -Path (Join-Path $bin 'bob.cmd') -Value $bobCmd
Set-Content -Encoding ascii -NoNewline -Path (Join-Path $bin 'bob') -Value $bobSh

$userPath = [Environment]::GetEnvironmentVariable('Path', 'User')
$entries = @($userPath -split ';' | Where-Object { $_ })
$binNorm = $bin.TrimEnd('\')
if (-not ($entries | Where-Object { [Environment]::ExpandEnvironmentVariables($_).TrimEnd('\') -eq $binNorm })) {
    [Environment]::SetEnvironmentVariable('Path', (($entries + $bin) -join ';'), 'User')
    Write-Host "Added $bin to your PATH. Open a new terminal to use it."
}

# The agent skill (Claude Code reads %USERPROFILE%\.claude\skills).
$skillDir = if ($env:BOB_SKILL_DIR) { $env:BOB_SKILL_DIR } else { Join-Path $env:USERPROFILE '.claude\skills\bob' }
New-Item -ItemType Directory -Force -Path $skillDir | Out-Null
Invoke-WebRequest -UseBasicParsing -Uri $skillUrl -OutFile (Join-Path $skillDir 'SKILL.md')

$v = (& (Join-Path $bin 'bob.cmd') version | Out-String).Trim()
if ($LASTEXITCODE -ne 0 -or -not $v) { throw 'Installed Bob failed to run in WSL.' }
Write-Host "$v installed in $bin, skill in $skillDir. Next: bob spec"

# The MCP server is optional: a failed download does not stop the install.
$mcp = Join-Path $bin 'bob-mcp.py'
try { Invoke-WebRequest -UseBasicParsing -Uri $mcpUrl -OutFile $mcp }
catch {
    Remove-Item $mcp -ErrorAction SilentlyContinue
    $mcp = $null
}
if ($mcp) {
    # Prefer the py launcher; python.exe may be the Microsoft Store placeholder.
    $py = @('python')
    if (Get-Command py.exe -ErrorAction SilentlyContinue) { $py = @('py', '-3') }
    else {
        $ok = $false
        try { $ok = (& python.exe -c 'print(1)' 2>$null) -eq '1' } catch { }
        if (-not $ok) { Write-Host 'The MCP server needs Python 3: winget install Python.Python.3.12' }
    }
    Write-Host "MCP (optional): claude mcp add -s user bob -- $($py -join ' ') `"$mcp`""
    Write-Host '  other clients: https://github.com/bndrwe/bob/blob/main/tools/mcp/README.md'
}
