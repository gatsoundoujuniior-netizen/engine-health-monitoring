"""Tests de l'adaptateur DASHlink sur une archive synthétique (jamais sur les vraies données)."""

from io import BytesIO
from zipfile import ZipFile

import numpy as np
import pytest
from scipy.io import savemat

from ehm.adapters.dashlink import candidate_parameters, flight_files, parameter_catalog


def _mat_bytes(parameters):
    buffer = BytesIO()
    savemat(buffer, parameters)
    return buffer.getvalue()


@pytest.fixture
def archive():
    flight = {
        "EGT_1": {"data": np.linspace(400, 650, 16), "Rate": 4, "Units": "DEG", "Description": "EXHAUST GAS TEMPERATURE"},
        "N1_1": {"data": np.linspace(20, 90, 16), "Rate": 4, "Units": "%RPM", "Description": "FAN SPEED"},
        "ALT": {"data": np.linspace(0, 35000, 4), "Rate": 1, "Units": "FEET", "Description": "PRESSURE ALTITUDE"},
        "WOW": {"data": np.ones(4), "Rate": 1, "Units": "", "Description": "WEIGHT ON WHEELS"},
    }
    buffer = BytesIO()
    with ZipFile(buffer, "w") as zip_file:
        zip_file.writestr("Tail_652_1/652200101092009.mat", _mat_bytes(flight))
        zip_file.writestr("__MACOSX/Tail_652_1/._652200101092009.mat", b"")
        zip_file.writestr("Tail_652_1/readme.txt", b"")
    buffer.seek(0)
    with ZipFile(buffer) as zip_file:
        yield zip_file


def test_flight_files_ignores_macos_metadata(archive):
    assert flight_files(archive) == ["Tail_652_1/652200101092009.mat"]


def test_parameter_catalog_keeps_source_metadata(archive):
    catalog = parameter_catalog(archive, flight_files(archive)[0]).set_index("parameter")
    assert set(catalog.index) == {"EGT_1", "N1_1", "ALT", "WOW"}
    assert catalog.loc["EGT_1", "n_points"] == 16
    assert catalog.loc["ALT", "source_Rate"] == 1
    assert catalog.loc["EGT_1", "source_Description"] == "EXHAUST GAS TEMPERATURE"


def test_candidate_parameters_finds_engine_and_flight_signals(archive):
    catalog = parameter_catalog(archive, flight_files(archive)[0])
    found = set(candidate_parameters(catalog)["parameter"])
    assert {"EGT_1", "N1_1", "ALT"} <= found
    assert "WOW" not in found


def test_candidate_parameters_matches_suffixed_names_only():
    import pandas as pd

    catalog = pd.DataFrame({
        "parameter": ["N1_2", "N2_1", "SN12", "ALT_1", "SALT", "TAT"],
        "fields": "data", "n_points": 1,
    })
    found = set(candidate_parameters(catalog)["parameter"])
    assert found == {"N1_2", "N2_1", "ALT_1", "TAT"}
