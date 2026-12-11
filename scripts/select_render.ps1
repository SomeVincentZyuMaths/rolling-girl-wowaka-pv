param([Parameter(Mandatory = $true)][string]$Video)
$ErrorActionPreference = 'Stop'
$target = Get-Item -LiteralPath $Video
if ($target.PSIsContainer -or $target.Length -eq 0) { throw "Empty or missing video: $Video" }
$shell = New-Object -ComObject Shell.Application
function Set-RenderSelection {
    foreach ($window in $shell.Windows()) {
        try {
            $view = $window.Document
            if ($view.Folder.Self.Path -ne $target.DirectoryName) { continue }
            $item = $view.Folder.ParseName($target.Name)
            if ($null -eq $item) { continue }
            $view.SelectItem($item, 29)
            $selection = $view.SelectedItems()
            if ($selection.Count -eq 1 -and $selection.Item(0).Path -eq $target.FullName) {
                return $true
            }
        } catch {}
    }
    return $false
}
# Use the actual newly written file; never infer the target from a directory listing.
Start-Process -FilePath explorer.exe -ArgumentList ('/select,"{0}"' -f $target.FullName)
for ($attempt = 0; $attempt -lt 35; $attempt++) {
    if (Set-RenderSelection) { Write-Output $target.FullName; exit 0 }
    Start-Sleep -Milliseconds 180
}
throw "Explorer did not confirm the selected item: $($target.FullName)"
