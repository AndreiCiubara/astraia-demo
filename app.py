import os
import json
from flask import Flask, render_template, request, redirect, url_for, flash
from flask_sqlalchemy import SQLAlchemy
from markupsafe import Markup, escape

# --- CONFIGURATION ---
basedir = os.path.abspath(os.path.dirname(__file__))
app = Flask(__name__)
app.config['SECRET_KEY'] = os.environ.get('ASTRAIA_SECRET_KEY', 'dev-only-change-me')
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///' + os.path.join(basedir, 'astraia_guided.db')
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
db = SQLAlchemy(app)

# --- DATABASE MODELS ---

class Report(db.Model):
    """
    Single model that holds all the data for the sustainability report.
    We use a JSON field for maximum flexibility.
    """
    id = db.Column(db.Integer, primary_key=True)
    company_name = db.Column(db.String(150), default="La Tua Azienda")
    report_year = db.Column(db.Integer, default=2025)
    
    # JSON field to hold all collected data, divided by section.
    data = db.Column(db.JSON, default=lambda: {
        "profile": {}, "strategy": {}, "environment": {}, 
        "social": {}, "governance": {}
    })
    
    # Completion status for each step
    steps_completed = db.Column(db.JSON, default=lambda: {
        "step_1": False, "step_2": False, "step_3": False,
        "step_4": False, "step_5": False
    })

# --- HELPER FUNCTIONS ---

def get_or_create_report():
    """Loads the existing report or creates a new one if it doesn't exist."""
    report = Report.query.first()
    if not report:
        report = Report()
        db.session.add(report)
        db.session.commit()
    return report

def nl2br(value):
    """Converts newlines into <br> HTML tags for display."""
    if not isinstance(value, str):
        return value
    # Escape user input first, then add the line breaks, so form text can't inject HTML.
    return Markup(escape(value).replace('\n', Markup('<br>\n')))

app.jinja_env.filters['nl2br'] = nl2br

# --- MAIN ROUTES AND DASHBOARD ---

@app.route('/')
def index():
    """Welcome page and main wizard dashboard."""
    report = get_or_create_report()
    
    # Calculate overall progress
    completed_count = sum(1 for completed in report.steps_completed.values() if completed)
    total_steps = len(report.steps_completed)
    progress_percentage = (completed_count / total_steps) * 100 if total_steps > 0 else 0

    return render_template('index.html', report=report, progress=progress_percentage)

# --- ROUTES FOR EACH WIZARD STEP ---

@app.route('/step/1', methods=['GET', 'POST'])
def step_1_profile():
    """Step 1: Company Profile."""
    report = get_or_create_report()
    if request.method == 'POST':
        # Save the company name at the root level
        report.company_name = request.form.get('company_name', report.company_name)
        
        # Update the JSON data for this step
        report_data = report.data.copy()
        report_data['profile'] = {
            'sede': request.form.get('sede'),
            'settore': request.form.get('settore'),
            'mercati': request.form.get('mercati'),
            'dipendenti': request.form.get('dipendenti'),
            'fatturato': request.form.get('fatturato'),
            'missione': request.form.get('missione')
        }
        report.data = report_data
        
        # Mark the step as completed
        steps = report.steps_completed.copy()
        steps['step_1'] = True
        report.steps_completed = steps
        
        db.session.commit()
        flash('Profilo aziendale salvato con successo!', 'success')
        return redirect(url_for('index'))
        
    return render_template('step_1_profile.html', report=report, data=report.data.get('profile', {}))


@app.route('/step/2', methods=['GET', 'POST'])
def step_2_strategy():
    """Step 2: Strategy and Governance."""
    report = get_or_create_report()
    if request.method == 'POST':
        report_data = report.data.copy()
        report_data['strategy'] = {
            'modello_business': request.form.get('modello_business'),
            'governance_sostenibilita': request.form.get('governance_sostenibilita'),
            'analisi_materialita': request.form.get('analisi_materialita')
        }
        report.data = report_data

        steps = report.steps_completed.copy()
        steps['step_2'] = True
        report.steps_completed = steps
        
        db.session.commit()
        flash('Strategia e Governance salvate con successo!', 'success')
        return redirect(url_for('index'))

    return render_template('step_2_strategy.html', report=report, data=report.data.get('strategy', {}))

@app.route('/step/3', methods=['GET', 'POST'])
def step_3_environment():
    """Step 3: Environmental Data."""
    report = get_or_create_report()
    if request.method == 'POST':
        report_data = report.data.copy()
        report_data['environment'] = {
            'emissioni_scope1': request.form.get('emissioni_scope1'),
            'emissioni_scope2': request.form.get('emissioni_scope2'),
            'politiche_mitigazione': request.form.get('politiche_mitigazione'),
            'risultati_obiettivi_clima': request.form.get('risultati_obiettivi_clima'),
            'gestione_rifiuti': request.form.get('gestione_rifiuti'),
            'packaging': request.form.get('packaging')
        }
        report.data = report_data

        steps = report.steps_completed.copy()
        steps['step_3'] = True
        report.steps_completed = steps

        db.session.commit()
        flash('Dati ambientali salvati con successo!', 'success')
        return redirect(url_for('index'))

    return render_template('step_3_environment.html', report=report, data=report.data.get('environment', {}))

@app.route('/step/4', methods=['GET', 'POST'])
def step_4_social():
    """Step 4: Social Data."""
    report = get_or_create_report()
    if request.method == 'POST':
        report_data = report.data.copy()
        report_data['social'] = {
            'composizione_forza_lavoro': request.form.get('composizione_forza_lavoro'),
            'salute_sicurezza': request.form.get('salute_sicurezza'),
            'formazione_sviluppo': request.form.get('formazione_sviluppo'),
            'fornitori': request.form.get('fornitori'),
            'comunita_locali': request.form.get('comunita_locali')
        }
        report.data = report_data

        steps = report.steps_completed.copy()
        steps['step_4'] = True
        report.steps_completed = steps

        db.session.commit()
        flash('Dati sociali salvati con successo!', 'success')
        return redirect(url_for('index'))

    return render_template('step_4_social.html', report=report, data=report.data.get('social', {}))

@app.route('/step/5', methods=['GET', 'POST'])
def step_5_governance():
    """Step 5: Governance Data."""
    report = get_or_create_report()
    if request.method == 'POST':
        report_data = report.data.copy()
        report_data['governance'] = {
            'condotta_aziendale': request.form.get('condotta_aziendale'),
            'lettera_ceo': request.form.get('lettera_ceo')
        }
        report.data = report_data

        steps = report.steps_completed.copy()
        steps['step_5'] = True
        report.steps_completed = steps

        db.session.commit()
        flash('Dati di governance salvati con successo!', 'success')
        return redirect(url_for('index'))

    return render_template('step_5_governance.html', report=report, data=report.data.get('governance', {}))

# --- ROUTE FOR FINAL REPORT GENERATION ---

@app.route('/report')
def generate_report():
    """Displays the final report generated with all the collected data."""
    report = get_or_create_report()
    return render_template('report.html', report=report, data=report.data)

# --- EXECUTION ---
if __name__ == '__main__':
    with app.app_context():
        db.create_all()
        get_or_create_report()
    app.run(debug=os.environ.get('FLASK_DEBUG') == '1')

