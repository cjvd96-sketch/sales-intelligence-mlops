$ErrorActionPreference = 'Stop'
$base = (Resolve-Path 'reports/informe_final').Path
$source = Join-Path $base 'documentos/Informe_Cientifico_Final_v1.1.0.docx'
$target = Join-Path $base 'resultados/Informe_Cientifico_Final_v1.1.0_revision.pdf'
$word = New-Object -ComObject Word.Application
$word.Visible = $false
$word.DisplayAlerts = 0
try {
  $doc = $word.Documents.Open($source, $false, $true)
  try {
    $doc.Repaginate()
    $pages = $doc.ComputeStatistics(2)
    $doc.ExportAsFixedFormat($target, 17)
    Write-Output "PAGES=$pages PDF=$target"
  } finally { $doc.Close(0) }
} finally { $word.Quit() }
