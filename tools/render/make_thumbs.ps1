Add-Type -AssemblyName System.Drawing
$src = Join-Path (Get-Location) 'renders'
$dst = Join-Path $src 'thumbs'
New-Item -ItemType Directory -Force -Path $dst | Out-Null
$files = Get-ChildItem -Path $src -Recurse -Filter *.png |
  Where-Object { $_.Directory.Name -in @('exterior', 'interior', 'landscape') }
$ok = 0
foreach ($f in $files) {
  try {
    $img = [System.Drawing.Image]::FromFile($f.FullName)
    $bmp = New-Object System.Drawing.Bitmap 640, 360
    $g = [System.Drawing.Graphics]::FromImage($bmp)
    $g.InterpolationMode = [System.Drawing.Drawing2D.InterpolationMode]::HighQualityBicubic
    $g.PixelOffsetMode = [System.Drawing.Drawing2D.PixelOffsetMode]::HighQuality
    $g.DrawImage($img, 0, 0, 640, 360)
    $out = Join-Path $dst ($f.BaseName + '.jpg')
    $bmp.Save($out, [System.Drawing.Imaging.ImageFormat]::Jpeg)
    $g.Dispose(); $bmp.Dispose(); $img.Dispose()
    $ok++
  } catch {
    Write-Output ("ERR " + $f.Name + " :: " + $_.Exception.Message)
  }
}
Write-Output ("THUMBS " + $ok + " / " + $files.Count)
