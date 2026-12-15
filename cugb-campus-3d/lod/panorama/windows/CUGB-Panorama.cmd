@echo off
setlocal
set "CUGB_CMD=%~f0"
powershell.exe -NoLogo -NoProfile -Command "$s=[IO.File]::ReadAllText($env:CUGB_CMD);$a=[regex]::Split($s,'(?m)^# POWERSHELL_PAYLOAD\r?$',2); if($a.Count -ne 2){throw 'Missing script payload'}; & ([ScriptBlock]::Create($a[1])); exit $LASTEXITCODE"
set "CUGB_EXIT=%ERRORLEVEL%"
echo.
if not "%CUGB_EXIT%"=="0" echo Some files are missing. See the error above and run the same file again to resume.
pause
exit /b %CUGB_EXIT%
# POWERSHELL_PAYLOAD

$ErrorActionPreference = 'Stop'
$ProgressPreference = 'SilentlyContinue'
Add-Type -AssemblyName System.Net.Http
[Net.ServicePointManager]::SecurityProtocol = [Net.SecurityProtocolType]::Tls12
[Net.ServicePointManager]::DefaultConnectionLimit = 4
$root = Join-Path (Split-Path -Parent $env:CUGB_CMD) 'CUGB-Panoramas'
[void][IO.Directory]::CreateDirectory($root)
$handler = New-Object Net.Http.HttpClientHandler
$handler.AutomaticDecompression = [Net.DecompressionMethods]::GZip -bor [Net.DecompressionMethods]::Deflate
$client = [Net.Http.HttpClient]::new($handler)
$client.Timeout = [TimeSpan]::FromSeconds(40)
$client.DefaultRequestHeaders.UserAgent.ParseAdd('CUGB-Panorama-Reference/1.0')
$script:denied = $false
$faces = 'f','r','b','l','u','d'

function OfficialResponse($task) {
    $response = ($task.GetAwaiter()).GetResult()
    $code = [int]$response.StatusCode
    if ($code -eq 403 -or $code -eq 429) { $script:denied = $true }
    try {
        if ($response.RequestMessage.RequestUri.Host -ne 'www.cugb.edu.cn') { throw 'Unexpected redirect host' }
        [void]$response.EnsureSuccessStatusCode()
        return ,(($response.Content.ReadAsByteArrayAsync().GetAwaiter()).GetResult())
    } finally { $response.Dispose() }
}

function EmbeddedJson([string]$html,[string]$marker) {
    $i = $html.IndexOf($marker,[StringComparison]::Ordinal)
    if ($i -lt 0) { throw "Official page does not contain $marker" }
    $first = $html.IndexOf('{',$i+$marker.Length)
    if ($first -lt 0) { throw 'No configuration object found' }
    $depth = 0; $quoted = $false; $escaped = $false
    for ($j=$first; $j -lt $html.Length; $j++) {
        $c=$html[$j]
        if ($quoted) {
            if ($escaped) { $escaped=$false }
            elseif ($c -eq [char]92) { $escaped=$true }
            elseif ($c -eq [char]34) { $quoted=$false }
        } else {
            if ($c -eq [char]34) { $quoted=$true }
            elseif ($c -eq [char]123) { $depth++ }
            elseif ($c -eq [char]125) {
                $depth--
                if ($depth -eq 0) {
                    return (ConvertFrom-Json -InputObject $html.Substring($first,$j-$first+1))
                }
            }
        }
    }
    throw 'Truncated official configuration'
}

function TourScenes([string]$kind,[string]$base,[string]$html) {
    if ($kind -eq 'campus') {
        $config=EmbeddedJson $html 'var jsonData='
        foreach ($s in $config.scenes) {
            if ($s.type -eq 1) {
                [pscustomobject]@{id=[string]$s.id; name=$s.name; asset=($s.path + '/imgs/mobile_%s.jpg')}
            }
        }
    } else {
        $state=EmbeddedJson $html 'window.__INITIAL_STATE__ ='
        $names=@{}
        foreach ($s in $state.data.product.config.scenes) { $names[[string]$s.id]=$s.name }
        [xml]$panos=$state.xml
        foreach ($s in $panos.SelectNodes('/krpano/scene')) {
            $direct=$s.SelectSingleNode('image/cube[contains(@url,"mobile_")]')
            if ($null -eq $direct) { throw 'Missing a gym panorama face template' }
            $id=$s.GetAttribute('scene_id')
            $asset=$direct.GetAttribute('url') -replace '^%\$cdnDomain\d+%',''
            [pscustomobject]@{id=$id; name=$names[$id]; asset=$asset}
        }
    }
}

function JpegSide([byte[]]$b) {
    if ($b.Length -lt 20 -or $b[0] -ne 255 -or $b[1] -ne 216 -or $b[-2] -ne 255 -or $b[-1] -ne 217) { return 0 }
    for ($i=2; $i+8 -lt $b.Length;) {
        if ($b[$i] -ne 255) { return 0 }
        $i++
        while ($i -lt $b.Length -and $b[$i] -eq 255) { $i++ }
        if ($i+7 -ge $b.Length) { return 0 }
        $m=$b[$i]; $i++
        if ($m -eq 218 -or $m -eq 217) { return 0 }
        if ($m -eq 1 -or ($m -ge 208 -and $m -le 215)) { continue }
        $size=256*[int]$b[$i]+[int]$b[$i+1]
        if ($size -lt 2 -or $i+$size -gt $b.Length) { return 0 }
        if ($m -in 192,193,194,195,197,198,199,201,202,203,205,206,207) {
            $h=256*[int]$b[$i+3]+[int]$b[$i+4]
            $w=256*[int]$b[$i+5]+[int]$b[$i+6]
            if ($h -eq $w -and $w -gt 0) { return $w }
            return 0
        }
        $i+=$size
    }
    return 0
}

function SaveTour([string]$kind,[string]$base) {
    Write-Host "Reading official $kind tour..."
    [byte[]]$page=OfficialResponse ($client.GetAsync($base))
    $scenes=@(TourScenes $kind $base ([Text.Encoding]::UTF8.GetString($page)))
    if ($scenes.Count -eq 0) { throw 'No scenes found on the official page' }
    $dest=Join-Path $root $kind
    [void][IO.Directory]::CreateDirectory($dest)
    $jobs=New-Object 'System.Collections.Generic.List[object]'
    $rows=New-Object 'System.Collections.Generic.List[object]'
    foreach ($s in $scenes) {
        if ($s.id -notmatch '^\d+$' -or $s.asset -notmatch '^/resource/prod/[a-zA-Z0-9_/%.-]+$' -or $s.asset.Contains('..') -or !$s.asset.Contains('%s')) {
            throw "Unexpected source path for scene $($s.id)"
        }
        $dir=Join-Path $dest $s.id; [void][IO.Directory]::CreateDirectory($dir)
        foreach ($f in $faces) {
            $p=Join-Path $dir ($f+'.jpg')
            $n=0; if ([IO.File]::Exists($p)) { $n=JpegSide ([IO.File]::ReadAllBytes($p)) }
            $row=[pscustomobject]@{scene=$s.id;name=$s.name;face=$f;pixels=$n;file=($s.id+'/'+$f+'.jpg')}
            $rows.Add($row)
            if ($n -le 0) {
                $jobs.Add([pscustomobject]@{path=$p;row=$row;url=($base+'assets'+$s.asset.Replace('%s',$f))})
            }
        }
    }
    Write-Host ("{0}: {1} scenes; {2} missing of {3} faces." -f $kind,$scenes.Count,$jobs.Count,$rows.Count)
    for($i=0;$i -lt $jobs.Count -and !$script:denied;$i+=4) {
        $last=[Math]::Min($i+3,$jobs.Count-1)
        $requests=@(for($j=$i;$j -le $last;$j++) {
            [pscustomobject]@{job=$jobs[$j];task=$client.GetAsync($jobs[$j].url)}
        })
        foreach($request in $requests) {
            try {
                [byte[]]$data=OfficialResponse $request.task
                $side=JpegSide $data
                if ($side -lt 1) { throw 'Response is not a complete square JPEG' }
                $tmp=$request.job.path+'.part'
                [IO.File]::WriteAllBytes($tmp,$data)
                Move-Item -LiteralPath $tmp -Destination $request.job.path -Force
                $request.job.row.pixels=$side
            } catch {
                Write-Warning ("{0}: {1}" -f $request.job.row.file,$_.Exception.Message)
            }
        }
        $pct=[int](100*($last+1)/$jobs.Count)
        Write-Progress -Activity "Downloading $kind" -Status "$($last+1) / $($jobs.Count) missing files checked" -PercentComplete $pct
    }
    Write-Progress -Activity "Downloading $kind" -Completed
    $rows | Export-Csv -LiteralPath (Join-Path $dest 'manifest.csv') -NoTypeInformation -Encoding UTF8
    $ok=@($rows | Where-Object {$_.pixels -gt 0}).Count
    $complete=@($rows | Group-Object scene | Where-Object {
        $sizes=@($_.Group | Select-Object -ExpandProperty pixels -Unique)
        $_.Count -eq 6 -and $sizes.Count -eq 1 -and $sizes[0] -gt 0
    }).Count
    Write-Host ("{0}: {1}/{2} complete scenes, {3}/{4} JPEG faces." -f $kind,$complete,$scenes.Count,$ok,$rows.Count)
    return ($complete -eq $scenes.Count)
}

$done=$true
try {
    try { if (!(SaveTour 'campus' 'https://www.cugb.edu.cn/pano/qjxy/b/')) { $done=$false } }
    catch { Write-Warning ("campus: "+$_.Exception.Message); $done=$false }
    if (!$script:denied) {
        try { if (!(SaveTour 'gym' 'https://www.cugb.edu.cn/pano/tyg/')) { $done=$false } }
        catch { Write-Warning ("gym: "+$_.Exception.Message); $done=$false }
    }
    if ($script:denied) { Write-Warning 'The official site returned HTTP 403 or 429. No further requests sent.' }
    Write-Host "Saved to: $root"
    if ($done) { Start-Process explorer.exe -ArgumentList ('"'+$root+'"'); exit 0 }
    exit 2
} finally { $client.Dispose() }
