$ErrorActionPreference = 'Stop'
$root = (Resolve-Path (Join-Path $PSScriptRoot '..\..\..')).Path
$docPath = Join-Path $root 'reports\informe_final\documentos\Informe_Cientifico_Final_v1.2.2.docx'
$pdfPath = Join-Path $root 'reports\informe_final\resultados\Informe_Cientifico_Final_v1.2.2.pdf'
if (Test-Path -LiteralPath $pdfPath) { throw 'El PDF ya existe; no se sobrescribe.' }
$word = $null
$doc = $null
try {
    $word = New-Object -ComObject Word.Application
    $word.Visible = $false
    $word.DisplayAlerts = 0
    $doc = $word.Documents.Open($docPath, $false, $false)
    foreach ($toc in $doc.TablesOfContents) { $toc.Update() }
    foreach ($tof in $doc.TablesOfFigures) { $tof.Update() }
    [void]$doc.Fields.Update()
    $doc.Repaginate()
    foreach ($toc in $doc.TablesOfContents) { $toc.Update() }
    foreach ($tof in $doc.TablesOfFigures) { $tof.Update() }
    $doc.Save()
    $doc.ExportAsFixedFormat($pdfPath, 17)
    $pages = $doc.ComputeStatistics(2)
    Write-Output "Paginas Word: $pages"
    Write-Output "PDF: $pdfPath"
} finally {
    if ($doc) { $doc.Close(0) }
    if ($word) { $word.Quit() }
}
