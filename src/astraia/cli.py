"""`flask --app astraia demo` fills the report with a fictional company, for demos and screenshots."""

from __future__ import annotations

import click
from flask import Flask

from .disclosures import STEPS
from .models import Report, db
from .validation import clean

# A fictional fresh-pasta maker, built from the examples in the form's own help texts.
DEMO: dict[str, dict[str, str]] = {
    "profile": {
        "company_name": "Pastificio Aurora S.r.l.",
        "sede": "Parma, Emilia-Romagna, Italia",
        "settore": "Produzione alimentare (pasta fresca artigianale)",
        "mercati": "78% Italia, 22% UE (Germania, Francia)",
        "dipendenti": "85",
        "fatturato": "16.100.000",
        "missione": "Creare prodotti di altissima qualità, rispettando la tradizione e utilizzando materie "
        "prime locali.",
    },
    "strategy": {
        "modello_business": "Il nostro modello si fonda su una filiera corta e controllata. La sostenibilità è "
        "integrata attraverso tre pilastri: Prodotto Eccellente, Persone al Centro, Radicamento nel Territorio.",
        "governance_sostenibilita": "Il Consiglio di Amministrazione ha la responsabilità ultima sulla strategia "
        "di sostenibilità. Il Direttore Operations è il Sustainability Champion e riporta al CdA ogni trimestre.",
        "analisi_materialita": "Temi ad alta priorità: salute e sicurezza, qualità del prodotto, gestione della "
        "filiera, consumi energetici.\nTemi a media priorità: risorse idriche, packaging sostenibile.",
    },
    "environment": {
        "emissioni_scope1": "175",
        "emissioni_scope2": "230",
        "politiche_mitigazione": "Nel 2025 abbiamo installato un impianto fotovoltaico da 50 kWp e completato la "
        "sostituzione dell'illuminazione con LED.",
        "risultati_obiettivi_clima": "Risultato 2025: intensità emissiva ridotta del 6%.\nObiettivo 2026: "
        "un'ulteriore riduzione del 7%.",
        "gestione_rifiuti": "Produzione totale di rifiuti: 122 t, riciclate all'88%. Donate 3 t di prodotto a "
        "enti caritatevoli.",
        "packaging": "Il 95% del packaging in cartone è in materiale riciclato certificato FSC. Avviato un test "
        "su vaschette in bioplastica.",
    },
    "social": {
        "composizione_forza_lavoro": "Dipendenti totali: 85 (80 a tempo indeterminato, 5 a tempo determinato).\n"
        "Donne in azienda: 55%; in ruoli manageriali: 40%.",
        "salute_sicurezza": "450 ore di formazione sulla sicurezza. Indice di frequenza infortuni sceso a 4,9; "
        "nessun infortunio grave.",
        "formazione_sviluppo": "22 ore medie di formazione pro capite. Il programma di mentoring interno ha "
        "coinvolto 10 coppie.",
        "fornitori": "Il 75% del valore degli acquisti di materie prime proviene da fornitori locali. Avviato "
        "un audit su 5 fornitori strategici.",
        "comunita_locali": "Sponsorizzazione del torneo di calcio giovanile, supporto all'evento 'Cibo e "
        "Cultura' e 3 studenti ospitati in alternanza scuola-lavoro.",
    },
    "governance": {
        "condotta_aziendale": "Adottato il Modello 231. Corsi anti-corruzione per i manager. Pagamento a 30 "
        "giorni per i piccoli fornitori, per sostenerne la liquidità.",
        "lettera_ceo": "Care lettrici e cari lettori,\nè con orgoglio che vi presentiamo il nostro primo report "
        "di sostenibilità. Il 2025 è stato un anno di consolidamento del nostro impegno.\nGrazie a chi lavora "
        "con noi ogni giorno.",
    },
}


def load_demo() -> Report:
    report = Report.current()
    for step in STEPS:
        result = clean(step, DEMO[step.data_key])
        if not result.ok:  # pragma: no cover - guarded by tests
            raise ValueError(f"demo data for step {step.number}: {result.errors}")
        report.save_step(step, result.values)
    return report


def register(app: Flask) -> None:
    @app.cli.command("demo")
    def demo() -> None:
        """Fill the report with a fictional company."""
        report = load_demo()
        db.session.commit()
        click.echo(f"Loaded demo data for {report.company_name}.")
