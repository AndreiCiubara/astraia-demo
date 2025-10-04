# astraia-demo
Astraia is a tool that helps companies with the Corporate Sustainability Reporting Directive

astraia_guidata_app/
│
├── app.py              # Logica principale dell'applicazione Flask
├── astraia_guided.db   # Database SQLite (verrà creato al primo avvio)
│
├── static/
│   └── styles.css      # Foglio di stile CSS
│
└── templates/
    ├── layout.html                 # Layout di base condiviso
    ├── index.html                  # Dashboard principale con gli step
    ├── step_1_profile.html         # Form per il profilo aziendale
    ├── step_2_strategy.html        # Form per strategia e governance
    ├── step_3_environment.html     # Form per i dati ambientali
    ├── step_4_social.html          # Form per i dati sociali
    ├── step_5_governance.html      # Form per governance e lettera CEO
    └── report.html                 # Template per il report finale
