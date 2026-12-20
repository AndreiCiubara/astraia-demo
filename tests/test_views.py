from astraia.cli import load_demo
from astraia.models import Report

from .conftest import csrf_token


def test_dashboard_starts_empty(client):
    page = client.get("/").get_data(as_text=True)
    assert "Avanzamento: 0%" in page
    assert "Requisiti ESRS con dati: 0 su 13" in page
    assert page.count('class="step-number"') == 5


def test_unknown_step_is_404(client):
    assert client.get("/step/6").status_code == 404


def test_saving_a_step_marks_it_done(app, client, submit):
    response = submit(1, company_name="Acme S.p.A.", dipendenti="85", fatturato="16.100.000")
    assert response.status_code == 302
    page = client.get("/").get_data(as_text=True)
    assert "Avanzamento: 20%" in page
    assert "Profilo aziendale salvato con successo!" in page
    with app.app_context():
        report = Report.current()
        assert report.company_name == "Acme S.p.A."
        assert report.data["profile"]["dipendenti"] == 85
        assert report.data["profile"]["fatturato"] == 16_100_000.0


def test_invalid_input_is_shown_back_with_errors(client, submit):
    response = submit(1, company_name="", dipendenti="ottantacinque")
    assert response.status_code == 422
    page = response.get_data(as_text=True)
    assert "Campo obbligatorio." in page
    assert 'value="ottantacinque"' in page
    assert 'aria-invalid="true"' in page


def test_saved_numbers_round_trip_through_the_form(client, submit):
    submit(3, emissioni_scope1="175,5", emissioni_scope2="230")
    page = client.get("/step/3").get_data(as_text=True)
    assert 'value="175,5"' in page
    assert 'value="230"' in page


def test_post_without_csrf_token_is_rejected(client):
    response = client.post("/step/1", data={"company_name": "Acme"})
    assert response.status_code == 400


def test_post_with_a_forged_token_is_rejected(client):
    csrf_token(client)  # start a session
    response = client.post("/step/1", data={"company_name": "Acme", "csrf_token": "forged"})
    assert response.status_code == 400


def test_report_escapes_user_text_and_keeps_line_breaks(client, submit):
    submit(5, condotta_aziendale="<script>alert(1)</script>\nseconda riga")
    page = client.get("/report").get_data(as_text=True)
    assert "<script>alert(1)</script>" not in page
    assert "&lt;script&gt;alert(1)&lt;/script&gt;<br>" in page
    assert "seconda riga" in page


def test_full_report_shows_metrics_and_content_index(app, client):
    with app.app_context():
        load_demo()
    page = client.get("/").get_data(as_text=True)
    assert "Avanzamento: 100%" in page
    assert "Genera il Report Finale" in page
    report = client.get("/report").get_data(as_text=True)
    assert "405 <span>tCO₂e</span>" in report
    assert "25,2 <span>tCO₂e / M€</span>" in report
    assert "€ 16.100.000" in report
    assert report.count("✓") == 13


def test_json_export(app, client):
    with app.app_context():
        load_demo()
    out = client.get("/report.json").get_json()
    assert out["company"] == "Pastificio Aurora S.r.l."
    assert out["esrs"]["E1"]["E1-6"]["datapoints"]["emissioni_scope2"]["value"] == 230.0
    assert set(out["esrs"]) == {"ESRS 2", "E1", "E5", "S1", "S2", "S3", "G1"}


def test_security_headers(client):
    response = client.get("/")
    assert response.headers["X-Content-Type-Options"] == "nosniff"
    assert response.headers["X-Frame-Options"] == "DENY"


def test_demo_command(app):
    result = app.test_cli_runner().invoke(args=["demo"])
    assert "Pastificio Aurora" in result.output
