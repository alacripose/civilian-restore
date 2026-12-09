ls -l ~/.dialin 2>/dev/null | head -10 || echo "no ~/.dialin"
python3 -c "import json,pathlib; p=pathlib.Path.home()/'.dialin'/'rings.json'; print(p.read_text()[:600] if p.is_file() else 'no rings.json')"
