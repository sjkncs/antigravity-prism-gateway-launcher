"""Build and validate the pinned Microsoft plugin; install with --install."""
import argparse
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--install', action='store_true')
    args = parser.parse_args()
    source = Path(__file__).resolve().parent/'vendor/TokenEconomizer'
    if not (source/'scripts/build_plugin.py').is_file():
        raise SystemExit('Run git submodule update --init first.')
    agy = shutil.which('agy') or str(Path.home()/'.gemini/bin'/('agy.exe' if sys.platform == 'win32' else 'agy'))
    if not Path(agy).is_file():
        raise SystemExit('Install the Antigravity CLI (agy) first.')
    if sys.version_info < (3,10):
        raise SystemExit('TokenEconomizer requires Python 3.10+.')
    # Keep an installed bundle at a stable user path even for hosts linking to it.
    base = Path.home()/'.local/share/antigravity-prism-gateway/bundles'
    base.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=base) as staging:
        subprocess.run([sys.executable, 'scripts/build_plugin.py','--out',staging],cwd=source,check=True)
        plugin=Path(staging)/'tokeneconomizer'
        subprocess.run([agy,'plugin','validate',str(plugin)],check=True)
        if args.install:
            dest=base/'TokenEconomizer-7993da53'
            if not dest.exists():
                plugin.rename(dest)
            subprocess.run([agy,'plugin','install',str(dest)],check=True)


if __name__ == '__main__':
    main()
