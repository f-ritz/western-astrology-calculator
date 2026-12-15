"""Build the Windows x64 application from the pinned environment."""
from pathlib import Path
import subprocess,sys
if __name__=="__main__":
    subprocess.run([sys.executable,"-m","PyInstaller","--noconfirm","--clean",
                    str(Path(__file__).with_name("astrology.spec"))],check=True)
