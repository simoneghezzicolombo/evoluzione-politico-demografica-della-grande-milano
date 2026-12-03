param([Parameter(Mandatory=$true)][string]$Directory)
Add-Type -AssemblyName System.Runtime.WindowsRuntime
$null=[Windows.Storage.StorageFile,Windows.Storage,ContentType=WindowsRuntime]
$null=[Windows.Storage.Streams.IRandomAccessStream,Windows.Storage.Streams,ContentType=WindowsRuntime]
$null=[Windows.Graphics.Imaging.BitmapDecoder,Windows.Graphics.Imaging,ContentType=WindowsRuntime]
$null=[Windows.Graphics.Imaging.SoftwareBitmap,Windows.Graphics.Imaging,ContentType=WindowsRuntime]
$null=[Windows.Media.Ocr.OcrEngine,Windows.Foundation,ContentType=WindowsRuntime]
$null=[Windows.Media.Ocr.OcrResult,Windows.Foundation,ContentType=WindowsRuntime]
$null=[Windows.Globalization.Language,Windows.Globalization,ContentType=WindowsRuntime]
$asTask = [System.WindowsRuntimeSystemExtensions].GetMethods() | Where-Object {
    $_.Name -eq 'AsTask' -and $_.IsGenericMethod -and $_.GetParameters().Length -eq 1 -and
    $_.GetParameters()[0].ParameterType.Name -eq 'IAsyncOperation' + [char]96 + '1'
} | Select-Object -First 1
function Wait-WinRt($Operation,[Type]$Type) {
    $task=$asTask.MakeGenericMethod($Type).Invoke($null,@($Operation))
    $task.GetAwaiter().GetResult()
}
$engine=[Windows.Media.Ocr.OcrEngine]::TryCreateFromLanguage([Windows.Globalization.Language]::new('it-IT'))
if ($null -eq $engine) { throw 'Componente OCR it-IT assente' }
Get-ChildItem -LiteralPath $Directory -Filter '*.png' | Sort-Object Name | ForEach-Object {
    $imageFile=Wait-WinRt ([Windows.Storage.StorageFile]::GetFileFromPathAsync($_.FullName)) ([Windows.Storage.StorageFile])
    $stream=Wait-WinRt ($imageFile.OpenAsync([Windows.Storage.FileAccessMode]::Read)) ([Windows.Storage.Streams.IRandomAccessStream])
    try {
        $decoder=Wait-WinRt ([Windows.Graphics.Imaging.BitmapDecoder]::CreateAsync($stream)) ([Windows.Graphics.Imaging.BitmapDecoder])
        $bitmap=Wait-WinRt ($decoder.GetSoftwareBitmapAsync()) ([Windows.Graphics.Imaging.SoftwareBitmap])
        try {
            $result=Wait-WinRt ($engine.RecognizeAsync($bitmap)) ([Windows.Media.Ocr.OcrResult])
            $words = foreach ($line in $result.Lines) {
                foreach ($word in $line.Words) {
                    $box = $word.BoundingRect
                    [PSCustomObject]@{ Text=$word.Text; X=$box.X; Y=$box.Y+$box.Height/2 }
                }
            }
            $rows = [Collections.Generic.List[string]]::new()
            $current = [Collections.Generic.List[object]]::new()
            $band = -100
            foreach ($word in ($words | Sort-Object Y,X)) {
                if ($word.Y-$band -gt 9) {
                    if ($current.Count) { $rows.Add((($current | Sort-Object X | ForEach-Object Text) -join ' ')) }
                    $current.Clear()
                    $band = $word.Y
                }
                $current.Add($word)
            }
            if ($current.Count) { $rows.Add((($current | Sort-Object X | ForEach-Object Text) -join ' ')) }
            $rows | Set-Content -LiteralPath ([IO.Path]::ChangeExtension($imageFile.Path,'.txt')) -Encoding utf8
        } finally { $bitmap.Dispose() }
    } finally { $stream.Dispose() }
}
