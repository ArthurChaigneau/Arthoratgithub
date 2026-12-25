#!/usr/bin/env python3
"""Photo webcam sous Windows, sans pip install : via WinRT/PowerShell.

Lancement :
    python webcam_photo.py [fichier.jpg]
"""
import subprocess
import sys
import tempfile
from datetime import datetime
from pathlib import Path
import base64

POWERSHELL = r'''
param([string]$Dossier, [string]$Nom)
$ErrorActionPreference = "Stop"

Add-Type -AssemblyName System.Runtime.WindowsRuntime

$asTaskAction = ([System.WindowsRuntimeSystemExtensions].GetMethods() |
    Where-Object { $_.Name -eq 'AsTask' -and $_.GetParameters().Count -eq 1 -and
                   $_.GetParameters()[0].ParameterType.Name -eq 'IAsyncAction' })[0]
$asTaskGeneric = ([System.WindowsRuntimeSystemExtensions].GetMethods() |
    Where-Object { $_.Name -eq 'AsTask' -and $_.GetParameters().Count -eq 1 -and
                   $_.GetParameters()[0].ParameterType.Name -eq 'IAsyncOperation`1' })[0]

function Await($WinRtTask, $ResultType) {
    $asTask = $asTaskGeneric.MakeGenericMethod($ResultType)
    $netTask = $asTask.Invoke($null, @($WinRtTask))
    try { $netTask.Wait(-1) | Out-Null }
    catch { throw $_.Exception.InnerException }
    $netTask.Result
}
function AwaitAction($WinRtAction) {
    $netTask = $asTaskAction.Invoke($null, @($WinRtAction))
    try { $netTask.Wait(-1) | Out-Null }
    catch { throw $_.Exception.InnerException }
}

[Windows.Media.Capture.MediaCapture, Windows.Media.Capture, ContentType = WindowsRuntime] | Out-Null
[Windows.Storage.StorageFolder, Windows.Storage, ContentType = WindowsRuntime] | Out-Null
[Windows.Media.MediaProperties.ImageEncodingProperties, Windows.Media.MediaProperties, ContentType = WindowsRuntime] | Out-Null

try {
    $mediaCapture = New-Object Windows.Media.Capture.MediaCapture
    AwaitAction ($mediaCapture.InitializeAsync())

    $folder = Await ([Windows.Storage.StorageFolder]::GetFolderFromPathAsync($Dossier)) ([Windows.Storage.StorageFolder])
    $file = Await ($folder.CreateFileAsync($Nom, [Windows.Storage.CreationCollisionOption]::ReplaceExisting)) ([Windows.Storage.StorageFile])

    $imgFormat = [Windows.Media.MediaProperties.ImageEncodingProperties]::CreateJpeg()
    AwaitAction ($mediaCapture.CapturePhotoToStorageFileAsync($imgFormat, $file))

    $mediaCapture.Dispose()
    Write-Output "OK"
}
catch {
    Write-Output "ERREUR: $($_.Exception.Message)"
    exit 1
}
'''


def prendre_photo(fichier=None):
    fichier = Path(fichier or f"webcam_{datetime.now():%Y%m%d_%H%M%S}.jpg").resolve()
    dossier, nom = str(fichier.parent), fichier.name

    with tempfile.NamedTemporaryFile(
        mode="w", suffix=".ps1", delete=False, encoding="utf-8"
    ) as script:
        script.write(POWERSHELL)
        script_path = script.name

    try:
        resultat = subprocess.run(
            ["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass",
             "-File", script_path, "-Dossier", dossier, "-Nom", nom],
            capture_output=True, text=True,
        )
    finally:
        Path(script_path).unlink(missing_ok=True)

    sortie = resultat.stdout.strip()
    if resultat.returncode != 0 or "OK" not in sortie:
        raise RuntimeError(
            "Échec de la capture webcam.\n"
            f"Détail : {sortie or resultat.stderr}\n\n"
            "Causes fréquentes : accès caméra désactivé dans "
            "Paramètres > Confidentialité et sécurité > Caméra, "
            "ou webcam déjà utilisée par une autre application."
        )
    return fichier

def image_to_base64(image_path):
    with open(image_path, "rb") as image:
        return base64.b64encode(image.read()).decode("utf-8")

def run(**args):
    filename = args.get("tempfile") or f"capture_{datetime.now():%Y%m%d_%H%M%S}.png"
    prendre_photo(filename)
    return image_to_base64(filename)
