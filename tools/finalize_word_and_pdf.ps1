param(
    [string]$DocxPath = "d:\Table\LH\build_dev_artifacts\thesis\draft\面向电液伺服系统的全集成组态平台核心技术研究与实现_送审优化版.docx",
    [string]$PdfPath  = "d:\Table\LH\build_dev_artifacts\thesis\draft\面向电液伺服系统的全集成组态平台核心技术研究与实现_送审优化版.pdf"
)

$ErrorActionPreference = "Stop"
$word = $null
$doc = $null

try {
    $word = New-Object -ComObject Word.Application
    $word.Visible = $false
    $word.DisplayAlerts = 0

    $doc = $word.Documents.Open($DocxPath)
    $doc.Repaginate()

    $tocCount = $doc.TablesOfContents.Count
    Write-Output "TablesOfContents count: $tocCount"
    for ($i = 1; $i -le $tocCount; $i++) {
        $toc = $doc.TablesOfContents.Item($i)
        $toc.Update()
    }
    $doc.Fields.Update() | Out-Null
    $doc.Repaginate()

    $pages = $doc.ComputeStatistics(2) # wdStatisticPages = 2
    Write-Output "Total pages: $pages"

    for ($i = 1; $i -le $tocCount; $i++) {
        $toc = $doc.TablesOfContents.Item($i)
        $lines = ($toc.Range.Text -split "`r`n|`r|`n") | Where-Object { $_.Trim() -ne "" }
        Write-Output "TOC[$i] lines: $($lines.Count)"
    }

    $doc.Save()
    $doc.ExportAsFixedFormat($PdfPath, 17) # wdExportFormatPDF = 17
    Write-Output "Saved DOCX and exported PDF: $PdfPath"
}
finally {
    if ($null -ne $doc) {
        try { $doc.Close($false) } catch {}
        [System.Runtime.InteropServices.Marshal]::ReleaseComObject($doc) | Out-Null
    }
    if ($null -ne $word) {
        try { $word.Quit($false) } catch {}
        [System.Runtime.InteropServices.Marshal]::ReleaseComObject($word) | Out-Null
    }
    [GC]::Collect()
    [GC]::WaitForPendingFinalizers()
}
