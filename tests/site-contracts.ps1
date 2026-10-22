param(
  [ValidateSet('global','home','research','about','post','accessibility','all')]
  [string]$Section = 'all',
  [string]$Hugo = 'hugo'
)
$ErrorActionPreference = 'Stop'
$campusRoot = Split-Path $PSScriptRoot -Parent
$campusTemp = Join-Path ([IO.Path]::GetTempPath()) ('ruanrui-campus-check-' + [guid]::NewGuid())
$campusOutput = Join-Path $campusTemp 'public'
$campusPreviousResources = $env:HUGO_RESOURCEDIR
try {
  $env:HUGO_RESOURCEDIR = Join-Path $campusTemp 'resources'
  & $Hugo --source $campusRoot --minify --environment production --destination $campusOutput --cacheDir (Join-Path $campusTemp 'cache') --noBuildLock
  if ($LASTEXITCODE -ne 0) { throw 'Hugo build failed' }
  & python -m unittest discover -s $PSScriptRoot -p 'test_*.py'
  if ($LASTEXITCODE -ne 0) { throw 'Publication-date tests failed' }
  & python -X utf8 (Join-Path $PSScriptRoot 'verify_site.py') --root $campusOutput --section $Section
  if ($LASTEXITCODE -ne 0) { throw 'Site verification failed' }
}
finally {
  $env:HUGO_RESOURCEDIR = $campusPreviousResources
  $campusAbsolute = [IO.Path]::GetFullPath($campusTemp)
  $campusAllowed = [IO.Path]::GetFullPath([IO.Path]::GetTempPath()).TrimEnd([IO.Path]::DirectorySeparatorChar) + [IO.Path]::DirectorySeparatorChar
  if ($campusAbsolute.StartsWith($campusAllowed, [StringComparison]::OrdinalIgnoreCase) -and (Test-Path -LiteralPath $campusAbsolute)) {
    Remove-Item -LiteralPath $campusAbsolute -Recurse -Force
  }
}
