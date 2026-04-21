Set-StrictMode -Version Latest
python -m pip uninstall -y ibapi | Out-Null
python -m pip install --upgrade pip setuptools wheel
python -m pip install -r .\requirements.txt