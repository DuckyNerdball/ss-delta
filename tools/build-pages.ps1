param([Parameter(Mandatory)][string]$OutputDirectory)

$ErrorActionPreference = 'Stop'
$source = Join-Path $PSScriptRoot '../site'
$outputAssets = Join-Path $OutputDirectory 'assets'
$outputScreenshots = Join-Path $outputAssets 'screenshots'
New-Item -ItemType Directory -Force -Path $outputScreenshots | Out-Null
Copy-Item -LiteralPath (Join-Path $source 'screenshots.html'), (Join-Path $source 'costumes.html') -Destination $OutputDirectory
$siteAssets = @('site.css', 'site-gallery.js', 'ss-delta-recomp-logo.png') | ForEach-Object { Join-Path $source "assets/$_" }
Copy-Item -LiteralPath $siteAssets -Destination $outputAssets
Copy-Item -Path (Join-Path $source 'assets/screenshots/*.jpg') -Destination $outputScreenshots

$markdown = Get-Content -LiteralPath (Join-Path $PSScriptRoot '../CHANGELOG.md') -Raw
$latest = [regex]::Match($markdown, '(?ms)^## (?<version>[^\r\n]+)\r?\n(?<body>.*?)(?=^## |\z)')
if (-not $latest.Success) { throw 'No release heading in CHANGELOG.md.' }

$version = [System.Net.WebUtility]::HtmlEncode($latest.Groups['version'].Value)
$latestHtml = (ConvertFrom-Markdown -InputObject $latest.Groups['body'].Value).Html
$highlights = [regex]::Matches($latestHtml, '(?s)<li>\s*<strong>(?<title>.*?)</strong>') |
    Select-Object -First 4 |
    ForEach-Object { '<li>' + ($_.Groups['title'].Value -replace '<[^>]+>', '') + '</li>' }
$summary = "<div class=`"release-highlights`"><h3>$version</h3>"
if ($highlights) { $summary += "<ul>$($highlights -join '')</ul>" }
$summary += '</div>'
$homeTemplate = Get-Content -LiteralPath (Join-Path $source 'index.html') -Raw
$homeTemplate.Replace('<!-- RELEASE_HIGHLIGHTS -->', $summary) |
    Set-Content -LiteralPath (Join-Path $OutputDirectory 'index.html') -Encoding utf8 -NoNewline

$releaseNotes = $markdown -replace '\A# Changelog\r?\n', ''
$history = (ConvertFrom-Markdown -InputObject $releaseNotes).Html
$history = $history.Replace('href="docs/GALLERY.md"', 'href="costumes.html"')
$history = $history.Replace('href="docs/', 'href="https://github.com/vita-recomps/ss-delta/blob/main/docs/')
$changelog = Get-Content -LiteralPath (Join-Path $source 'changelog.html') -Raw
$changelog.Replace('<!-- CHANGELOG_CONTENT -->', $history) |
    Set-Content -LiteralPath (Join-Path $OutputDirectory 'changelog.html') -Encoding utf8 -NoNewline
