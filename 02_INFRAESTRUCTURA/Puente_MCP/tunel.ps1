param([switch]$Configurar)
$ErrorActionPreference = 'Stop'
$dir = Join-Path $env:LOCALAPPDATA ICT4Bridge
$cli = Join-Path $dir 'client\tunnel-client.exe'
$archivo = Join-Path $dir 'runtime.dpapi'
if ($Configurar) {
    $Host.UI.RawUI.WindowTitle = 'ICT 4.0 - Activacion privada'
    Write-Host 'Pegue solo la clave ICT4-tunnel-runtime (Tunnels Read y Use). No se mostrara.'
    $clave = Read-Host 'Clave del tunel' -AsSecureString
} else {
    $clave = Get-Content -LiteralPath $archivo | ConvertTo-SecureString
}
try {
    $env:CONTROL_PLANE_API_KEY = [System.Net.NetworkCredential]::new('', $clave).Password
    if ($env:CONTROL_PLANE_API_KEY -notmatch '^sk-[a-zA-Z0-9_-]{20,}$') {throw 'Formato de clave no valido'}
    if ($Configurar) {
        & $cli doctor --profile ict4
        if ($LASTEXITCODE -ne 0) {throw 'El diagnostico no paso. No se guardo la clave.'}
        $clave | ConvertFrom-SecureString | Set-Content -LiteralPath $archivo
        Start-ScheduledTask -TaskName ICT4-Tunel
        Write-Host 'Cliente iniciado. Puede cerrar la ventana.'
    } else {
        & $cli run --profile ict4
        exit $LASTEXITCODE
    }
} finally {
    Remove-Item Env:CONTROL_PLANE_API_KEY -ErrorAction SilentlyContinue
    $clave.Dispose()
}
