param([string]$ConfigPath = (Join-Path $env:USERPROFILE '.gemini\config\config.json'))
$ErrorActionPreference = 'Stop'
try {
    $config = Get-Content -LiteralPath $ConfigPath -Raw -Encoding UTF8 | ConvertFrom-Json -ErrorAction Stop
} catch {
    throw 'Could not read the UTF-8 gateway configuration.'
}
if (!$config.gateway.enabled -or $config.gateway.url.TrimEnd('/') -ne 'http://127.0.0.1:39863') {
    throw 'Expected an enabled loopback gateway on port 39863.'
}
$request = [Net.HttpWebRequest]::Create('http://127.0.0.1:39863/v1/models')
$request.Proxy = $null
$request.AllowAutoRedirect = $false
$request.Timeout = 5000
$request.Headers['Authorization'] = 'Bearer ' + $config.gateway.apiKey
$response = $request.GetResponse()
try {
    if ([int]$response.StatusCode -ne 200) { throw 'Unexpected catalog response.' }
    $reader = New-Object IO.StreamReader($response.GetResponseStream())
    try { $catalog = $reader.ReadToEnd() | ConvertFrom-Json } finally { $reader.Dispose() }
    if (!$catalog.data.Count) { throw 'Empty model catalog.' }
    [pscustomobject]@{ Status = [int]$response.StatusCode; Models = $catalog.data.Count }
} finally { $response.Dispose() }
