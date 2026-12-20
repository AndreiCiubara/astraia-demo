"""The reporting wizard, declared as data.

Every question Astraia asks is a `Field`, and every field names the ESRS disclosure requirement
it feeds. Routes, forms, validation, the report, the JSON export and the README figure are all
generated from `STEPS`, so adding a disclosure means adding one `Field` here.

The mapping to ESRS (Commission Delegated Regulation (EU) 2023/2772, "Set 1") is indicative:
it tells a first-time reporter where each answer belongs, not whether it is sufficient.
Storage keys are unchanged from the first prototype, so existing reports still load.
"""

from __future__ import annotations

from dataclasses import dataclass
from enum import StrEnum


class Pillar(StrEnum):
    GENERAL = "general"
    ENVIRONMENT = "environment"
    SOCIAL = "social"
    GOVERNANCE = "governance"


class Kind(StrEnum):
    TEXT = "text"
    LONGTEXT = "longtext"
    INTEGER = "integer"
    DECIMAL = "decimal"
    MONEY = "money"

    @property
    def numeric(self) -> bool:
        return self in (Kind.INTEGER, Kind.DECIMAL, Kind.MONEY)


@dataclass(frozen=True)
class Disclosure:
    """One ESRS disclosure requirement, e.g. E1-6."""

    standard: str
    code: str
    title: str
    pillar: Pillar


@dataclass(frozen=True)
class Field:
    key: str
    name: str
    """Short English name, used in the JSON export and the docs."""
    label: str
    help: str
    kind: Kind
    disclosure: Disclosure | None
    placeholder: str = ""
    rows: int = 4
    required: bool = False
    unit: str | None = None
    section: str | None = None
    """Sub-heading shown above this field in the form."""

    @property
    def max_length(self) -> int:
        return 200 if self.kind is Kind.TEXT else 10_000


@dataclass(frozen=True)
class Step:
    number: int
    data_key: str
    title: str
    heading: str
    intro: str
    summary: str
    saved_message: str
    fields: tuple[Field, ...]

    @property
    def flag(self) -> str:
        """Key of this step in `Report.steps_completed`."""
        return f"step_{self.number}"


# --- ESRS disclosure requirements used by the wizard ------------------------------------------

SBM_1 = Disclosure("ESRS 2", "SBM-1", "Strategy, business model and value chain", Pillar.GENERAL)
GOV_1 = Disclosure(
    "ESRS 2", "GOV-1", "The role of the administrative, management and supervisory bodies", Pillar.GENERAL
)
IRO_1 = Disclosure(
    "ESRS 2",
    "IRO-1",
    "Processes to identify and assess material impacts, risks and opportunities",
    Pillar.GENERAL,
)
E1_3 = Disclosure(
    "E1", "E1-3", "Actions and resources in relation to climate change policies", Pillar.ENVIRONMENT
)
E1_4 = Disclosure(
    "E1", "E1-4", "Targets related to climate change mitigation and adaptation", Pillar.ENVIRONMENT
)
E1_6 = Disclosure("E1", "E1-6", "Gross Scopes 1, 2, 3 and Total GHG emissions", Pillar.ENVIRONMENT)
E5_5 = Disclosure("E5", "E5-5", "Resource outflows", Pillar.ENVIRONMENT)
S1_6 = Disclosure("S1", "S1-6", "Characteristics of the undertaking's employees", Pillar.SOCIAL)
S1_13 = Disclosure("S1", "S1-13", "Training and skills development metrics", Pillar.SOCIAL)
S1_14 = Disclosure("S1", "S1-14", "Health and safety metrics", Pillar.SOCIAL)
S2_1 = Disclosure("S2", "S2-1", "Policies related to value chain workers", Pillar.SOCIAL)
S3_1 = Disclosure("S3", "S3-1", "Policies related to affected communities", Pillar.SOCIAL)
G1_1 = Disclosure("G1", "G1-1", "Business conduct policies and corporate culture", Pillar.GOVERNANCE)

# --- The five steps ---------------------------------------------------------------------------

STEPS: tuple[Step, ...] = (
    Step(
        number=1,
        data_key="profile",
        title="Profilo Aziendale",
        heading="Step 1: Profilo Aziendale",
        intro="Iniziamo con le informazioni di base. Questi dati appariranno nella prima sezione del tuo report.",
        summary="Inserisci le informazioni di base sulla tua azienda, come la sede, il settore e la missione.",
        saved_message="Profilo aziendale salvato con successo!",
        fields=(
            Field(
                "company_name",
                "Legal name",
                "Denominazione Azienda",
                "Il nome legale completo della tua impresa.",
                Kind.TEXT,
                None,
                required=True,
            ),
            Field(
                "sede",
                "Headquarters",
                "Sede",
                'Indica la città e la regione della sede principale. Esempio: "Parma, Emilia-Romagna, Italia".',
                Kind.TEXT,
                SBM_1,
                placeholder="Es. Parma, Emilia-Romagna, Italia",
            ),
            Field(
                "settore",
                "Sector",
                "Settore",
                'Descrivi brevemente il tuo settore di attività. Esempio: "Produzione alimentare (pasta fresca)".',
                Kind.TEXT,
                SBM_1,
                placeholder="Es. Produzione alimentare (pasta fresca artigianale)",
            ),
            Field(
                "mercati",
                "Markets",
                "Mercati di riferimento",
                "Elenca i principali mercati in cui operi, anche con percentuali. "
                'Esempio: "78% Italia, 22% UE (Germania, Francia)".',
                Kind.TEXT,
                SBM_1,
                placeholder="Es. 78% Italia, 22% UE (Germania, Francia)",
            ),
            Field(
                "dipendenti",
                "Employees (headcount)",
                "Numero Dipendenti",
                "Indica il numero totale di dipendenti alla fine del periodo di riferimento.",
                Kind.INTEGER,
                SBM_1,
                placeholder="Es. 85",
            ),
            Field(
                "fatturato",
                "Revenue",
                "Fatturato Annuo (€)",
                'Riporta il fatturato dell\'anno di riferimento. Esempio: "16100000".',
                Kind.MONEY,
                SBM_1,
                placeholder="Es. 16100000",
                unit="EUR",
            ),
            Field(
                "missione",
                "Mission",
                "Missione Aziendale",
                "Descrivi in una o due frasi lo scopo e i valori fondamentali della tua azienda.",
                Kind.LONGTEXT,
                SBM_1,
                placeholder="Es. Creare prodotti di altissima qualità, rispettando la tradizione e utilizzando "
                "materie prime locali...",
            ),
        ),
    ),
    Step(
        number=2,
        data_key="strategy",
        title="Strategia e Governance",
        heading="Step 2: Strategia e Governance della Sostenibilità",
        intro="Descrivi come la sostenibilità è integrata nel cuore della tua azienda.",
        summary="Descrivi il tuo modello di business, la governance della sostenibilità e l'analisi di materialità.",
        saved_message="Strategia e Governance salvate con successo!",
        fields=(
            Field(
                "modello_business",
                "Strategy and business model",
                "Strategia e Modello di Business",
                "Spiega come la tua azienda crea valore. Descrivi come la sostenibilità è parte della tua "
                "strategia, ad esempio attraverso la scelta di fornitori locali, l'efficienza energetica, o il "
                "benessere dei dipendenti. Puoi strutturare il testo per punti o come un paragrafo descrittivo.",
                Kind.LONGTEXT,
                SBM_1,
                placeholder="Es. Il nostro modello si fonda su una filiera corta e controllata. La sostenibilità è "
                "integrata attraverso tre pilastri: Prodotto Eccellente, Persone al Centro, Radicamento nel "
                "Territorio...",
                rows=8,
            ),
            Field(
                "governance_sostenibilita",
                "Sustainability governance",
                "Governance della Sostenibilità",
                "Chi è responsabile della sostenibilità in azienda? Descrivi i ruoli e i processi. Esempio: "
                "\"Il CdA ha la responsabilità ultima. Il Direttore Operations è il 'Sustainability Champion' e "
                "riporta al CdA trimestralmente. Esiste un comitato trasversale che si riunisce "
                'periodicamente...".',
                Kind.LONGTEXT,
                GOV_1,
                placeholder="Es. Il Consiglio di Amministrazione (CdA) ha la responsabilità ultima sulla strategia "
                "di sostenibilità...",
                rows=6,
            ),
            Field(
                "analisi_materialita",
                "Double materiality assessment",
                "Analisi di Doppia Materialità",
                "Descrivi brevemente i risultati della tua analisi di materialità. Quali sono i temi di "
                "sostenibilità più importanti (materiali) per la tua azienda e per i tuoi stakeholder? Elenca i "
                "temi ad alta e media priorità.",
                Kind.LONGTEXT,
                IRO_1,
                placeholder="Es. L'analisi ha identificato i seguenti temi prioritari.\nTemi ad Alta Priorità: "
                "Salute e sicurezza, Qualità prodotto, Gestione filiera, Consumi energetici...\nTemi a Media "
                "Priorità: Gestione risorse idriche, Packaging sostenibile...",
                rows=8,
            ),
        ),
    ),
    Step(
        number=3,
        data_key="environment",
        title="Performance Ambientale",
        heading="Step 3: Performance Ambientale",
        intro="Raccogli i dati chiave relativi all'impatto ambientale della tua attività (ESRS E1, E2, E5).",
        summary="Raccogli i dati relativi a emissioni, consumi energetici, gestione dei rifiuti e packaging.",
        saved_message="Dati ambientali salvati con successo!",
        fields=(
            Field(
                "emissioni_scope1",
                "Scope 1 GHG emissions",
                "Emissioni Scope 1 (tCO₂e)",
                "Emissioni dirette da fonti di proprietà o controllate (es. gas per riscaldamento, carburante "
                "veicoli aziendali). Inserisci il valore numerico.",
                Kind.DECIMAL,
                E1_6,
                placeholder="Es. 175",
                unit="tCO2e",
                section="Cambiamento Climatico (ESRS E1)",
            ),
            Field(
                "emissioni_scope2",
                "Scope 2 GHG emissions",
                "Emissioni Scope 2 (tCO₂e)",
                "Emissioni indirette dalla generazione di energia elettrica acquistata. Inserisci il valore "
                "numerico.",
                Kind.DECIMAL,
                E1_6,
                placeholder="Es. 230",
                unit="tCO2e",
            ),
            Field(
                "politiche_mitigazione",
                "Climate mitigation actions",
                "Politiche di Mitigazione Climatica",
                'Descrivi le azioni intraprese per ridurre le emissioni. Esempio: "Installazione impianto '
                'fotovoltaico da 50 kWp; Sostituzione lampade con LED...".',
                Kind.LONGTEXT,
                E1_3,
                placeholder="Es. Nel 2025 abbiamo installato un impianto fotovoltaico e completato la sostituzione "
                "con illuminazione a LED...",
                rows=5,
            ),
            Field(
                "risultati_obiettivi_clima",
                "Climate results and targets",
                "Risultati e Obiettivi Climatici",
                'Indica i risultati raggiunti e i prossimi obiettivi. Esempio: "Riduzione intensità emissiva '
                'del 6% nel 2025. Obiettivo 2026: -7%".',
                Kind.LONGTEXT,
                E1_4,
                placeholder="Es. Risultato 2025: L'intensità emissiva è stata ridotta del 6%. Obiettivo 2026: "
                "Ridurre ulteriormente l'intensità del 7%...",
            ),
            Field(
                "gestione_rifiuti",
                "Waste and food waste",
                "Gestione Rifiuti e Spreco Alimentare",
                "Descrivi come gestisci i rifiuti. Includi dati quantitativi se disponibili (es. tonnellate "
                "totali, % riciclo, donazioni alimentari).",
                Kind.LONGTEXT,
                E5_5,
                placeholder="Es. Produzione totale rifiuti: 122 ton. Percentuale riciclo: 88%. Donato 3 ton. di "
                "prodotto a enti caritatevoli...",
                rows=5,
                section="Inquinamento e Rifiuti (ESRS E2 & E5)",
            ),
            Field(
                "packaging",
                "Packaging",
                "Packaging Sostenibile",
                'Descrivi le caratteristiche del tuo packaging. Esempio: "95% del cartone da materiale riciclato '
                'FSC. Avviato test su vaschette in bioplastica...".',
                Kind.LONGTEXT,
                E5_5,
                placeholder="Es. Il 95% del nostro packaging in cartone è realizzato con materiale riciclato "
                "certificato FSC...",
            ),
        ),
    ),
    Step(
        number=4,
        data_key="social",
        title="Performance Sociale",
        heading="Step 4: Performance Sociale",
        intro="Dati relativi alla forza lavoro, alla catena del valore e all'impatto sulla comunità "
        "(ESRS S1, S2, S3).",
        summary="Inserisci le informazioni sulla tua forza lavoro, la catena di fornitura e le relazioni con la "
        "comunità.",
        saved_message="Dati sociali salvati con successo!",
        fields=(
            Field(
                "composizione_forza_lavoro",
                "Workforce composition",
                "Composizione della Forza Lavoro",
                'Descrivi la composizione dei tuoi dipendenti. Esempio: "Dipendenti totali: 85 (80 tempo '
                'indeterminato, 5 determinato). Donne: 55%. Donne in ruoli manageriali: 40%".',
                Kind.LONGTEXT,
                S1_6,
                placeholder="Es. Dipendenti totali: 85 (80 a tempo indeterminato, 5 a tempo determinato).\nDonne "
                "in azienda: 55%...",
                section="Forza Lavoro Propria (ESRS S1)",
            ),
            Field(
                "salute_sicurezza",
                "Health and safety",
                "Salute e Sicurezza",
                'Riporta i dati sulla sicurezza. Esempio: "Ore di formazione: 450. Indice frequenza infortuni: '
                '4.9. Nessun infortunio grave".',
                Kind.LONGTEXT,
                S1_14,
                placeholder="Es. Ore di formazione sulla sicurezza: 450 ore totali.\nRisultato 2025: L'indice di "
                "frequenza infortuni è sceso a 4.9...",
            ),
            Field(
                "formazione_sviluppo",
                "Training and development",
                "Formazione e Sviluppo",
                'Descrivi le iniziative per lo sviluppo dei dipendenti. Esempio: "Ore medie formazione '
                'pro-capite: 22. Programma di mentoring interno ha coinvolto 10 coppie...".',
                Kind.LONGTEXT,
                S1_13,
                placeholder="Es. Ore medie di formazione pro-capite: 22 ore/anno.\nProgramma di mentoring "
                "interno...",
            ),
            Field(
                "fornitori",
                "Suppliers",
                "Gestione Fornitori",
                'Descrivi il tuo rapporto con i fornitori. Esempio: "75% valore acquisti da fornitori locali. '
                'Avviato audit su 5 fornitori strategici per verificare Codice di Condotta".',
                Kind.LONGTEXT,
                S2_1,
                placeholder="Es. Il 75% del valore dei nostri acquisti di materie prime proviene da fornitori "
                "locali...",
                section="Catena del Valore e Comunità (ESRS S2 & S3)",
            ),
            Field(
                "comunita_locali",
                "Local communities",
                "Relazioni con le Comunità Locali",
                'Elenca le iniziative a supporto della comunità locale. Esempio: "Sponsorizzazione torneo '
                "calcio giovanile. Supporto evento 'Cibo e Cultura'. Ospitati 3 studenti in alternanza "
                'scuola-lavoro".',
                Kind.LONGTEXT,
                S3_1,
                placeholder="Es. Abbiamo rinnovato la sponsorizzazione del torneo di calcio giovanile e supportato "
                "l'evento 'Cibo e Cultura' del nostro Comune...",
            ),
        ),
    ),
    Step(
        number=5,
        data_key="governance",
        title="Governance e Lettera CEO",
        heading="Step 5: Performance di Governance e Lettera del CEO",
        intro="Elementi finali per completare il tuo report (ESRS G1).",
        summary="Descrivi le politiche di condotta aziendale e scrivi la lettera introduttiva "
        "dell'amministratore.",
        saved_message="Dati di governance salvati con successo!",
        fields=(
            Field(
                "condotta_aziendale",
                "Business conduct policies",
                "Politiche di Condotta Aziendale",
                'Descrivi le politiche chiave per assicurare una condotta etica. Esempi: "Adozione Modello 231. '
                "Corsi anti-corruzione per i manager. Politica di pagamento a 30 giorni per piccoli fornitori per "
                'supportarne la liquidità".',
                Kind.LONGTEXT,
                G1_1,
                placeholder="Es. Abbiamo adottato un Modello di Organizzazione, Gestione e Controllo ai sensi del "
                "D.Lgs. 231/2001...",
                rows=6,
                section="Condotta Aziendale (ESRS G1)",
            ),
            Field(
                "lettera_ceo",
                "CEO letter",
                "Lettera Introduttiva",
                "Scrivi qui la lettera dell'Amministratore Delegato (o di chi per lui/lei). Dovrebbe essere un "
                "messaggio personale che introduce il report, riflette sull'impegno dell'azienda e ringrazia gli "
                "stakeholder.",
                Kind.LONGTEXT,
                None,
                placeholder="Es. Care lettrici e cari lettori, è con orgoglio che vi presentiamo il nostro report. "
                "Il 2025 è stato un anno di consolidamento del nostro impegno...",
                rows=12,
                section="Lettera dell'Amministratore Delegato",
            ),
        ),
    ),
)

STEP_BY_NUMBER: dict[int, Step] = {step.number: step for step in STEPS}


_STANDARD_ORDER = ("ESRS 2", "E1", "E2", "E3", "E4", "E5", "S1", "S2", "S3", "S4", "G1")
_ESRS2_ORDER = ("BP", "GOV", "SBM", "IRO")


def esrs_order(d: Disclosure) -> tuple[int, int, int]:
    """Sort key that follows the order of the standards: ESRS 2 (BP, GOV, SBM, IRO), E1…E5, S1…S4, G1."""
    prefix, number = d.code.rsplit("-", 1)
    group = _ESRS2_ORDER.index(prefix) if d.standard == "ESRS 2" else 0
    return _STANDARD_ORDER.index(d.standard), group, int(number)


def disclosures() -> list[Disclosure]:
    """Every disclosure requirement the wizard collects data for, once each, in ESRS order."""
    seen = {f.disclosure.code: f.disclosure for step in STEPS for f in step.fields if f.disclosure}
    return sorted(seen.values(), key=esrs_order)
