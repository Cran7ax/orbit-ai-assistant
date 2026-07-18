# ================================
# ORBIT REFACTORING SCRIPT
# ================================
# PowerShell script to reorganize Orbit project structure
# Run this from the project root: .\reorganize-project.ps1

Write-Host "🚀 Starting Orbit Project Reorganization..." -ForegroundColor Cyan
Write-Host ""

# ================================
# 1. CREATE NEW DIRECTORY STRUCTURE
# ================================
Write-Host "📁 Creating new directory structure..." -ForegroundColor Yellow

$directories = @(
    "tests\unit",
    "tests\integration", 
    "tests\manual",
    "tests\fixtures",
    "docs\api",
    "docs\features"
)

foreach ($dir in $directories) {
    if (-not (Test-Path $dir)) {
        New-Item -ItemType Directory -Path $dir -Force | Out-Null
        Write-Host "  ✓ Created: $dir" -ForegroundColor Green
    } else {
        Write-Host "  • Already exists: $dir" -ForegroundColor Gray
    }
}

Write-Host ""

# ================================
# 2. MOVE DOCUMENTATION FILES
# ================================
Write-Host "📚 Organizing documentation files..." -ForegroundColor Yellow

$docMoves = @{
    "COMMUNICATION_API_REFERENCE.md" = "docs\api\"
    "COMMS_QUICK_REFERENCE.md" = "docs\api\"
    "COMMUNICATION_ENHANCED.md" = "docs\features\"
    "COMMUNICATION_QUICK_START.md" = "docs\features\"
    "COMMUNICATION_TEST_PROMPTS.md" = "docs\features\"
    "ORBIT_COMMS_PHASE2_COMPLETE.md" = "docs\features\"
}

foreach ($file in $docMoves.Keys) {
    if (Test-Path $file) {
        $destination = $docMoves[$file]
        Move-Item -Path $file -Destination $destination -Force
        Write-Host "  ✓ Moved: $file -> $destination" -ForegroundColor Green
    } else {
        Write-Host "  ⚠ Not found: $file" -ForegroundColor DarkYellow
    }
}

Write-Host ""

# ================================
# 3. REORGANIZE TEST FILES
# ================================
Write-Host "🧪 Organizing test files..." -ForegroundColor Yellow

# Unit tests
$unitTests = @(
    "tests\test_config.py",
    "tests\test_orbit.py"
)

foreach ($test in $unitTests) {
    if (Test-Path $test) {
        $filename = Split-Path $test -Leaf
        Move-Item -Path $test -Destination "tests\unit\$filename" -Force
        Write-Host "  ✓ Moved to unit/: $filename" -ForegroundColor Green
    }
}

# Integration tests
$integrationTests = @(
    "tests\test_full_integration.py",
    "tests\test_phase2_integration.py",
    "tests\test_phase2.py",
    "tests\test_phase3.py",
    "tests\test_phase4.py"
)

foreach ($test in $integrationTests) {
    if (Test-Path $test) {
        $filename = Split-Path $test -Leaf
        Move-Item -Path $test -Destination "tests\integration\$filename" -Force
        Write-Host "  ✓ Moved to integration/: $filename" -ForegroundColor Green
    }
}

# Manual tests (from root)
$manualTestsRoot = @(
    "test_all_features_manual.py",
    "test_comms_system.py",
    "test_communication_enhanced.py",
    "test_gmail_setup.py"
)

foreach ($test in $manualTestsRoot) {
    if (Test-Path $test) {
        Move-Item -Path $test -Destination "tests\manual\$test" -Force
        Write-Host "  ✓ Moved to manual/: $test" -ForegroundColor Green
    }
}

# Manual tests (from tests folder)
$manualTestsFolder = @(
    "tests\test_all_features.py",
    "tests\test_automated_features.py",
    "tests\test_full_schedule.py"
)

foreach ($test in $manualTestsFolder) {
    if (Test-Path $test) {
        $filename = Split-Path $test -Leaf
        Move-Item -Path $test -Destination "tests\manual\$filename" -Force
        Write-Host "  ✓ Moved to manual/: $filename" -ForegroundColor Green
    }
}

Write-Host ""

# ================================
# 4. CREATE __init__.py FILES
# ================================
Write-Host "🔧 Creating __init__.py files..." -ForegroundColor Yellow

$initDirs = @(
    "tests",
    "tests\unit",
    "tests\integration",
    "tests\manual",
    "tests\fixtures"
)

foreach ($dir in $initDirs) {
    $initFile = Join-Path $dir "__init__.py"
    if (-not (Test-Path $initFile)) {
        New-Item -ItemType File -Path $initFile -Force | Out-Null
        Set-Content -Path $initFile -Value "# Test package"
        Write-Host "  ✓ Created: $initFile" -ForegroundColor Green
    }
}

Write-Host ""

# ================================
# 5. BACKUP OLD FILES
# ================================
Write-Host "💾 Creating backup of old requirements.txt..." -ForegroundColor Yellow

if (Test-Path "requirements.txt") {
    Copy-Item "requirements.txt" "requirements.txt.backup" -Force
    Write-Host "  ✓ Backed up: requirements.txt -> requirements.txt.backup" -ForegroundColor Green
}

if (Test-Path "setup.py") {
    Copy-Item "setup.py" "setup.py.backup" -Force
    Write-Host "  ✓ Backed up: setup.py -> setup.py.backup" -ForegroundColor Green
}

Write-Host ""

# ================================
# 6. REPLACE WITH NEW FILES
# ================================
Write-Host "📝 Updating configuration files..." -ForegroundColor Yellow

if (Test-Path "requirements-clean.txt") {
    Copy-Item "requirements-clean.txt" "requirements.txt" -Force
    Write-Host "  ✓ Updated: requirements.txt" -ForegroundColor Green
}

if (Test-Path "setup-improved.py") {
    Copy-Item "setup-improved.py" "setup.py" -Force
    Write-Host "  ✓ Updated: setup.py" -ForegroundColor Green
}

Write-Host ""

# ================================
# 7. SUMMARY
# ================================
Write-Host "✅ REORGANIZATION COMPLETE!" -ForegroundColor Green
Write-Host ""
Write-Host "📋 Summary of changes:" -ForegroundColor Cyan
Write-Host "  • Documentation organized into docs/api/ and docs/features/"
Write-Host "  • Tests organized into unit/, integration/, and manual/"
Write-Host "  • Created clean requirements.txt"
Write-Host "  • Updated setup.py with find_packages()"
Write-Host "  • Old files backed up with .backup extension"
Write-Host ""
Write-Host "🔄 Next steps:" -ForegroundColor Cyan
Write-Host "  1. Review the new structure: dir /s /b"
Write-Host "  2. Reinstall dependencies: pip install -r requirements.txt"
Write-Host "  3. Run tests: python -m pytest tests/"
Write-Host "  4. Update your README.md with new INSTALLATION.md content"
Write-Host ""
Write-Host "📚 Documentation files created:" -ForegroundColor Cyan
Write-Host "  • PROJECT_STRUCTURE.md - Complete directory layout"
Write-Host "  • INSTALLATION.md - Installation guide for README"
Write-Host "  • requirements.txt - Clean dependencies list"
Write-Host "  • requirements-optional.txt - Optional features"
Write-Host ""
