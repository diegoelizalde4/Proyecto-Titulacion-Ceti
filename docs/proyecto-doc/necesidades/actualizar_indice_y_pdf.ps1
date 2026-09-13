param(
  [string]$Docx = "D:\Proyecto Ceti\docs\proyecto-doc\Project Charter CardioDetect.docx",
  [string]$Pdf  = "C:\Users\diego\AppData\Local\Temp\claude\D--Proyecto-Ceti\03a407d4-d5a8-4335-aac4-637ca4b0507a\scratchpad\charter.pdf"
)

$word = New-Object -ComObject Word.Application
$word.Visible = $false
$word.DisplayAlerts = 0
try {
  $doc = $word.Documents.Open($Docx, $false, $false)

  # Actualiza todos los campos (TOC, numeros de pagina)
  foreach ($sr in $doc.StoryRanges) { $null = $sr.Fields.Update() }
  if ($doc.TablesOfContents.Count -gt 0) { $doc.TablesOfContents.Item(1).Update() }
  foreach ($sr in $doc.StoryRanges) { $null = $sr.Fields.Update() }

  $pages = $doc.ComputeStatistics(2)   # wdStatisticPages
  $words = $doc.ComputeStatistics(0)   # wdStatisticWords
  Write-Output ("PAGINAS: " + $pages)
  Write-Output ("PALABRAS: " + $words)
  Write-Output ("TOC count: " + $doc.TablesOfContents.Count)

  $doc.Save()
  $doc.ExportAsFixedFormat($Pdf, 17)   # wdExportFormatPDF
  $doc.Close(0)
  Write-Output "PDF OK"
}
finally {
  $word.Quit()
  [System.Runtime.InteropServices.Marshal]::ReleaseComObject($word) | Out-Null
}
