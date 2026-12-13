#!/usr/bin/env pwsh
<#
.SYNOPSIS
    Sign PathManager executable with code signing certificate

.DESCRIPTION
    Uses signtool.exe to sign the built executable. Requires a valid code signing certificate.

.PARAMETER CertificateThumbprint
    Thumbprint of the code signing certificate in the certificate store

.PARAMETER CertificateFile
    Path to .pfx certificate file (alternative to thumbprint)

.PARAMETER CertificatePassword
    Password for .pfx certificate file

.PARAMETER TimestampServer
    RFC3161 timestamp server URL (default: http://timestamp.digicert.com)

.PARAMETER InputFile
    Path to the executable to sign

.PARAMETER OutputFile
    Path for signed output (defaults to overwriting input)

.EXAMPLE
    .\signtool.ps1 -CertificateThumbprint "ABC123..." -InputFile "dist\pathmanager.exe"

.EXAMPLE
    .\signtool.ps1 -CertificateFile "cert.pfx" -CertificatePassword "secret" -InputFile "dist\pathmanager.exe"
#>

param(
    [Parameter(Mandatory=$false)]
    [string]$CertificateThumbprint,

    [Parameter(Mandatory=$false)]
    [string]$CertificateFile,

    [Parameter(Mandatory=$false)]
    [string]$CertificatePassword,

    [Parameter(Mandatory=$false)]
    [string]$TimestampServer = "http://timestamp.digicert.com",

    [Parameter(Mandatory=$true)]
    [string]$InputFile,

    [Parameter(Mandatory=$false)]
    [string]$OutputFile
)

# Validate inputs
if (-not (Test-Path $InputFile)) {
    Write-Error "Input file not found: $InputFile"
    exit 1
}

if (-not $CertificateThumbprint -and -not $CertificateFile) {
    Write-Error "Either -CertificateThumbprint or -CertificateFile must be provided"
    exit 1
}

# Find signtool
$signtoolPaths = @(
    "C:\Program Files (x86)\Windows Kits\10\bin\*\x64\signtool.exe",
    "C:\Program Files\Windows Kits\10\bin\*\x64\signtool.exe",
    "C:\Program Files (x86)\Windows Kits\10\bin\10.0.*\x64\signtool.exe"
)

$signtool = $null
foreach ($path in $signtoolPaths) {
    $found = Get-Item $path -ErrorAction SilentlyContinue | Sort-Object VersionInfo.FileVersion -Descending | Select-Object -First 1
    if ($found) {
        $signtool = $found.FullName
        break
    }
}

if (-not $signtool) {
    Write-Error "signtool.exe not found. Install Windows SDK."
    exit 1
}

Write-Host "Using signtool: $signtool"

# Build sign command
$signArgs = @(
    "sign",
    "/fd", "SHA256",
    "/tr", $TimestampServer,
    "/td", "SHA256",
    "/v"
)

if ($CertificateThumbprint) {
    $signArgs += "/sha1", $CertificateThumbprint
}
elseif ($CertificateFile) {
    if (-not (Test-Path $CertificateFile)) {
        Write-Error "Certificate file not found: $CertificateFile"
        exit 1
    }
    $signArgs += "/f", $CertificateFile
    if ($CertificatePassword) {
        $signArgs += "/p", $CertificatePassword
    }
}

$signArgs += $InputFile

Write-Host "Signing $InputFile..."
$result = & $signtool @signArgs

if ($LASTEXITCODE -ne 0) {
    Write-Error "Signing failed with exit code $LASTEXITCODE"
    exit $LASTEXITCODE
}

Write-Host "Signing successful!"

# Verify signature
Write-Host "Verifying signature..."
$verifyArgs = @("verify", "/pa", "/v", $InputFile)
& $signtool @verifyArgs

if ($LASTEXITCODE -ne 0) {
    Write-Warning "Signature verification failed"
    exit 1
}

Write-Host "Signature verified successfully!"