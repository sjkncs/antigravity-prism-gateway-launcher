"""Create a persistent per-user desktop entry for an installed Antigravity App."""
import argparse
import os
from pathlib import Path
import shutil
import subprocess
import sys


def install(app=None, launcher=None):
    if sys.platform == 'darwin':
        import shlex
        bundle = next((p for p in ([Path(app)] if app else [
            Path('/Applications/Antigravity.app'), Path.home()/'Applications/Antigravity.app'])
                       if p.is_dir()), None)
        if not bundle:
            raise SystemExit('Install Antigravity.app or specify --app PATH.')
        path = Path.home()/'Desktop/Antigravity + Prism.command'
        content = '#!/bin/sh\nexec /usr/bin/open -a ' + shlex.quote(str(bundle.resolve())) + ' --args --remote-debugging-address=127.0.0.1 --remote-debugging-port=0\n'
        if path.exists() and path.read_text() != content:
            raise SystemExit('A different shortcut already occupies ' + str(path))
        path.write_text(content)
        path.chmod(0o700)
        print(path)
    elif os.name == 'nt':
        paths = ([Path(launcher or app)] if launcher or app else [
            Path(os.environ['LOCALAPPDATA'])/'Programs/Antigravity/Antigravity.exe',
            Path(os.environ['ProgramFiles'])/'Antigravity/Antigravity.exe'])
        target = next((p.resolve() for p in paths if p.is_file()), None)
        if not target:
            raise SystemExit('Specify --app PATH to Antigravity.exe or --launcher PATH to an installed Prism launcher.')
        executable = shutil.which('powershell.exe') if launcher else str(target)
        args = ('-NoProfile -WindowStyle Hidden -File "' + str(target) + '"') if launcher else '--remote-debugging-address=127.0.0.1 --remote-debugging-port=0'
        script = """
$ErrorActionPreference='Stop'
$dest=Join-Path ([Environment]::GetFolderPath('DesktopDirectory')) 'Antigravity Prism Gateway.lnk'
$link=(New-Object -ComObject WScript.Shell).CreateShortcut($dest)
if ((Test-Path -LiteralPath $dest) -and ($link.TargetPath -ne $env:PRISM_TARGET -or $link.Arguments -ne $env:PRISM_ARGS)) {throw 'Different shortcut already exists'}
$link.TargetPath=$env:PRISM_TARGET
$link.Arguments=$env:PRISM_ARGS
$link.WorkingDirectory=$env:PRISM_WORKDIR
$link.Save()
Write-Output $dest
"""
        subprocess.run(['powershell.exe','-NoProfile','-NonInteractive','-Command',script],
                       env=dict(os.environ, PRISM_TARGET=executable, PRISM_ARGS=args,
                                PRISM_WORKDIR=str(target.parent)), check=True)
    else:
        raise SystemExit('Requires Windows or macOS.')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    group = parser.add_mutually_exclusive_group()
    group.add_argument('--app')
    group.add_argument('--launcher', help='Windows: existing local Prism .ps1 launcher')
    opts = parser.parse_args()
    install(opts.app, opts.launcher)
