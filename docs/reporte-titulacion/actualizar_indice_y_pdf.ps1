# Abre el reporte en Word, actualiza el índice, las listas de tablas y figuras y los
# números de página, cuenta las páginas y exporta el PDF junto al .docx.
param(
  [string]$Docx = "D:\Proyecto Ceti\docs\reporte-titulacion\CardioDetect_Reporte_de_Proyecto.docx"
)
$Pdf = [System.IO.Path]::ChangeExtension($Docx, ".pdf")
$word = New-Object -ComObject Word.Application
$word.Visible = $false
$word.DisplayAlerts = 0
try {
  $doc = $word.Documents.Open($Docx, $false, $false)
  foreach ($sr in $doc.StoryRanges) { $null = $sr.Fields.Update() }
  foreach ($t in $doc.TablesOfContents) { $t.Update() }
  foreach ($t in $doc.TablesOfFigures) { $t.Update() }
  foreach ($sr in $doc.StoryRanges) { $null = $sr.Fields.Update() }
  Write-Output ("PAGINAS: " + $doc.ComputeStatistics(2))
  Write-Output ("PALABRAS: " + $doc.ComputeStatistics(0))
  $doc.Save()
  $doc.ExportAsFixedFormat($Pdf, 17)
  $doc.Close(0)
  Write-Output "PDF: $Pdf"
}
finally {
  $word.Quit()
  [System.Runtime.InteropServices.Marshal]::ReleaseComObject($word) | Out-Null
}
