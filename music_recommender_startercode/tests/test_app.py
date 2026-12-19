"""Headless tests for the Streamlit app (app.py), in demo mode. No network."""

from pathlib import Path

import pytest
from streamlit.testing.v1 import AppTest

APP = str(Path(__file__).resolve().parent.parent / "app.py")


def demo_app(**inputs):
    at = AppTest.from_file(APP, default_timeout=60).run()
    at.toggle[0].set_value(True)  # demo mode
    if "search_by" in inputs:
        at.radio[0].set_value(inputs["search_by"]).run()
    for i, value in inputs.get("text", {}).items():
        at.text_input[i].set_value(value)
    if "profile" in inputs:
        at.selectbox[0].set_value(inputs["profile"])
    if "alerts" in inputs:
        at.toggle[2].set_value(inputs["alerts"])
    return at.run()


@pytest.mark.parametrize("alerts", [True, False])
def test_demo_run_shows_artist_cards(alerts):
    at = demo_app(profile="metalhead", search_by="City name", text={0: "Denver", 1: "co"}, alerts=alerts)
    at.button[0].click().run()
    assert not at.exception
    assert any("Demo mode" in w.value for w in at.warning)
    assert len(at.subheader) == 3 and all(s.value.startswith("#") for s in at.subheader)


def test_invalid_state_is_rejected_before_anything_runs():
    at = demo_app(search_by="City name", text={1: "C1"})
    assert not at.exception
    assert "two-letter code" in at.error[0].value
    assert len(at.tabs) == 0


def test_songs_and_artists_tabs_need_no_button():
    at = demo_app(profile="pop_happy")
    assert not at.exception
    assert len(at.tabs) == 3
    assert len(at.dataframe) >= 1  # the top songs table


def test_zip_search_runs_and_labels_results():
    at = demo_app(profile="metalhead", text={0: "90012"})
    at.button[0].click().run()
    assert not at.exception
    assert "within 50 mi of 90012" in at.button[0].label
    assert len(at.subheader) == 3


def test_invalid_zip_is_rejected():
    at = demo_app(text={0: "LA"})
    assert not at.exception
    assert "isn't a ZIP code" in at.error[0].value


# --- friendly errors: failures show a short st.error, never a traceback -------

def _patched_app(monkeypatch, fake_run_report, **inputs):
    import streamlit as st
    st.cache_data.clear()  # don't reuse a cached report from another test
    monkeypatch.setattr("src.pipeline.run_report", fake_run_report)
    at = demo_app(**inputs)
    at.button[0].click().run()
    return at


def _report(near=None, events_by_artist=None, with_artist=True):
    from src.artists import recommend_artists
    from src.pipeline import ArtistReport, PipelineResult, Report
    from src.profiles import PROFILES
    from src.recommender import load_catalog

    reports = []
    if with_artist:
        pick = recommend_artists(PROFILES["metalhead"], load_catalog(), k=3)[0]
        reports = [ArtistReport(1, pick, {"ok": True, "events": []}, {"ok": False}, {"ok": False})]
    result = PipelineResult("metalhead", None, None, reports, no_shows_found=True,
                            events_by_artist=events_by_artist or {}, near=near)
    return Report(result, alerts=None, demo=False)


def test_unexpected_pipeline_crash_shows_friendly_error(monkeypatch):
    def boom(*args, **kwargs):
        raise RuntimeError("secret internal detail")
    at = _patched_app(monkeypatch, boom, profile="metalhead", text={0: "90012"})
    assert not at.exception
    assert "Something went wrong" in at.error[0].value
    assert "secret internal detail" not in at.error[0].value
    assert len(at.tabs) == 3  # the other tabs still render


def test_seatgeek_down_is_reported_as_an_error(monkeypatch):
    at = _patched_app(monkeypatch, lambda *a, **k: _report(with_artist=False), profile="metalhead")
    assert not at.exception
    assert "Couldn't reach SeatGeek" in at.error[0].value


def test_zip_with_no_shows_shows_error(monkeypatch):
    fake = lambda *a, **k: _report(near="within 50 mi of 99950", events_by_artist={"Alice Cooper": []})
    at = _patched_app(monkeypatch, fake, profile="metalhead", text={0: "99950"})
    assert not at.exception
    assert "No concerts found within 50 mi of 99950" in at.error[0].value
    assert len(at.subheader) == 1  # best matches are still shown
