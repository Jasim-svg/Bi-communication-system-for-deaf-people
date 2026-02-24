Add-Type -AssemblyName System.IO.Compression.FileSystem
$docxPath = "d:\project for people\project for deaf people.docx"
$outputPath = "d:\project for people\extracted_content.txt"

try {
    $zip = [System.IO.Compression.ZipFile]::OpenRead($docxPath)
    $entry = $zip.GetEntry("word/document.xml")
    if ($entry) {
        $stream = $entry.Open()
        $reader = New-Object System.IO.StreamReader($stream)
        $xml = $reader.ReadToEnd()
        $reader.Close()
        $stream.Close()
        $zip.Dispose()
        
        # Extract text from w:t tags
        $matches = [regex]::Matches($xml, '<w:t.*?>(.*?)</w:t>')
        $text = $matches | ForEach-Object { $_.Groups[1].Value }
        $text -join " " | Out-File $outputPath -Encoding utf8
        Write-Output "Successfully extracted content to $outputPath"
    } else {
        $zip.Dispose()
        Write-Error "word/document.xml not found in the docx file."
    }
} catch {
    Write-Error "Failed to process docx: $_"
}
