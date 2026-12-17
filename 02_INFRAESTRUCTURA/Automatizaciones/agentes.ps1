param([switch]$Configurar)
$ErrorActionPreference = 'Stop'
$dir = Join-Path $env:LOCALAPPDATA ICT4Bridge
$archivo = Join-Path $dir 'agentes.dpapi'
$python = (Get-Content -LiteralPath "$dir\python.local" -Raw).Trim()
if ($Configurar) {
    $Host.UI.RawUI.WindowTitle = 'ICT 4.0 - Token de agentes'
    Write-Host 'Pegue el token de Agentes del espacio de trabajo. No use la clave del tunel.'
    $clave = Read-Host 'Token de agentes' -AsSecureString
} else {
    if (!(Test-Path -LiteralPath $archivo)) {exit 0}
    $clave = Get-Content -LiteralPath $archivo | ConvertTo-SecureString
}
try {
    $env:ICT4_TOKEN = [System.Net.NetworkCredential]::new('', $clave).Password
    if ($env:ICT4_TOKEN.Length -lt 20 -or $env:ICT4_TOKEN -match '\s|^sk-') {throw 'Token no valido'}
    if ($Configurar) {
        $clave | ConvertFrom-SecureString | Set-Content -LiteralPath $archivo
        Start-ScheduledTask -TaskName ICT4-Despacho
        Write-Host 'Token guardado con cifrado de Windows. Puede cerrar esta ventana.'
    } else {
        & $python -I "$dir\despacho.py"
        exit $LASTEXITCODE
    }
} finally {
    Remove-Item Env:ICT4_TOKEN -ErrorAction SilentlyContinue
    $clave.Dispose()
}
