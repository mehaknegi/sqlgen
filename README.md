# Intelligent SQL Query Generator (P09)
Natural-language question -> SQL -> safety checks -> read-only execution -> explanation.

Run locally:  pip install -r requirements.txt && python app.py
Tests:        pip install pytest && pytest
Deploy:       push to GitHub, import the repo in Vercel (framework: Other), Deploy.

Files: db.py (sample DB) | generator.py (NL->SQL) | validator.py (text check) |
executor.py (read-only run) | explain.py (summary) | app.py (Flask routes) | templates/index.html (UI)
