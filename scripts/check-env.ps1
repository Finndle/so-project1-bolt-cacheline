# CCAR project environment check (Windows PowerShell 5.1+)
# Usage: powershell -NoProfile -ExecutionPolicy Bypass -File scripts/check-env.ps1

$ErrorActionPreference = "SilentlyContinue"

Write-Host "== CCAR environment check ==" -ForegroundColor Cyan
Write-Host ("Time: " + (Get-Date -Format "yyyy-MM-dd HH:mm:ss"))
Write-Host ("Host: " + $env:COMPUTERNAME)
Write-Host ("PS:   " + $PSVersionTable.PSVersion.ToString())
Write-Host ""

$tools = @(
    @{Name="git";     Required=$true},
    @{Name="cmake";   Required=$true},
    @{Name="python";  Required=$true},
    @{Name="docker";  Required=$true},
    @{Name="ninja";   Required=$false},
    @{Name="clang";   Required=$false},
    @{Name="perf";    Required=$false},
    @{Name="llvm-bolt"; Required=$false},
    @{Name="hyperfine"; Required=$false}
)

$missingRequired = @()
Write-Host "== Tools ==" -ForegroundColor Cyan
foreach ($t in $tools) {
    $cmd = Get-Command $t.Name
    if ($cmd) {
        Write-Host ("[OK]   {0,-10} {1}" -f $t.Name, $cmd.Source)
    } else {
        $level = if ($t.Required) { "FAIL" } else { "WARN" }
        Write-Host ("[{0}] {1,-10} missing" -f $level, $t.Name)
        if ($t.Required) { $missingRequired += $t.Name }
    }
}
Write-Host ""

Write-Host "== Versions ==" -ForegroundColor Cyan
if (Get-Command git)   { git --version }
if (Get-Command cmake) { cmake --version | Select-Object -First 1 }
if (Get-Command python){ python --version }
if (Get-Command docker){ docker --version }
Write-Host ""

Write-Host "== Docker daemon ==" -ForegroundColor Cyan
$dockerOK = $false
$dockerVersion = docker version --format "{{.Server.Version}}" 2>$null
if ($LASTEXITCODE -eq 0 -and $dockerVersion) {
    $dockerOK = $true
    Write-Host ("[OK] Docker server " + $dockerVersion)
    docker info --format "OSType={{.OSType}} Arch={{.Architecture}} CPUs={{.NCPU}} Memory={{.MemTotal}}"
} else {
    Write-Host "[FAIL] Docker daemon not reachable. Start Docker Desktop first."
    Write-Host "       Do not run: docker build ... until this is fixed."
}
Write-Host ""

Write-Host "== WSL ==" -ForegroundColor Cyan
$wslOK = $false
$wsl = Get-Command wsl
if ($wsl) {
    $wslStatus = wsl --status 2>$null
    if ($LASTEXITCODE -eq 0) {
        $wslOK = $true
        Write-Host "[OK] WSL available"
        wsl -l -q
    } else {
        Write-Host "[FAIL] WSL command exists but is not usable (access denied or no distro)."
    }
} else {
    Write-Host "[WARN] wsl not found"
}
Write-Host ""

Write-Host "== CPU / memory / disk ==" -ForegroundColor Cyan
Write-Host ("Logical processors: " + $env:NUMBER_OF_PROCESSORS)
$cpu = Get-CimInstance Win32_Processor -ErrorAction SilentlyContinue | Select-Object -First 1
if ($cpu) {
    Write-Host ("CPU: " + $cpu.Name)
    if ($cpu.NumberOfCores) {
        Write-Host ("Cores/Threads: " + $cpu.NumberOfCores + "/" + $cpu.NumberOfLogicalProcessors)
    }
} else {
    Write-Host "CPU model: unavailable (CIM access denied)"
}
$os = Get-CimInstance Win32_OperatingSystem -ErrorAction SilentlyContinue
if ($os) {
    $memGB = [math]::Round($os.TotalVisibleMemorySize / 1MB, 1)
    Write-Host ("Memory: " + $memGB + " GB")
} else {
    Write-Host "Memory: unavailable (CIM access denied)"
}
try {
    [System.IO.DriveInfo]::GetDrives() | ForEach-Object {
        if ($_.IsReady) {
            $freeGB = [math]::Round($_.AvailableFreeSpace / 1GB, 1)
            $totalGB = [math]::Round($_.TotalSize / 1GB, 1)
            Write-Host ("{0} free {1} GB / {2} GB" -f $_.Name, $freeGB, $totalGB)
        }
    }
} catch {
    Write-Host "Disk: unavailable"
}
Write-Host ""

Write-Host "== Project ==" -ForegroundColor Cyan
Write-Host ("cwd: " + (Get-Location))
if (Test-Path .git) {
    Write-Host "[OK] git repo"
    git status --short
} else {
    Write-Host "[WARN] not a git repo"
}
Write-Host ""

if ($missingRequired.Count -gt 0) {
    Write-Host ("RESULT: FAIL, missing required tools: " + ($missingRequired -join ", ")) -ForegroundColor Red
    exit 1
}

if ($dockerOK -and $wslOK) {
    Write-Host "RESULT: Docker and WSL are both available." -ForegroundColor Green
    Write-Host "Next: wsl -d Ubuntu-22.04, then source scripts/wsl-env.sh" -ForegroundColor Green
} else {
    Write-Host "RESULT: basic checks done, but Docker or WSL still needs attention." -ForegroundColor Yellow
}
exit 0
