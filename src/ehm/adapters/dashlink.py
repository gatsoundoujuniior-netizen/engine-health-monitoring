"""Inspect MATLAB flight files in a DASHlink archive."""

from io import BytesIO
from pathlib import Path
from zipfile import ZipFile

import numpy as np
import pandas as pd
from scipy.io import loadmat


def flight_files(archive):
    """Return the MATLAB members without extracting the archive."""
    return sorted(
        name for name in archive.namelist()
        if Path(name).suffix.lower() == ".mat"
        and not name.startswith("__MACOSX/")
        and not Path(name).name.startswith("._")
    )


def parameter_catalog(archive: ZipFile, member: str) -> pd.DataFrame:
    """Read one flight and preserve the scalar metadata as named by the source."""
    flight = loadmat(BytesIO(archive.read(member)), simplify_cells=True)
    rows = []
    for name, parameter in flight.items():
        if name.startswith("__") or not isinstance(parameter, dict):
            continue
        data = parameter.get("data")
        row = {
            "parameter": name,
            "n_points": np.size(data) if data is not None else None,
            "fields": ", ".join(parameter),
        }
        for field, value in parameter.items():
            if field != "data" and np.isscalar(value):
                row[f"source_{field}"] = value
        rows.append(row)
    if not rows:
        raise ValueError(f"Aucun paramètre structuré dans {member}")
    return pd.DataFrame(rows)


def candidate_parameters(catalog: pd.DataFrame) -> pd.DataFrame:
    """Find possible engine and flight signals by name or source metadata."""
    # Lookarounds instead of \b: "_" is a word character, so \bN1\b misses "N1_1".
    keywords = (
        r"EGT|EXHAUST|(?<![A-Z0-9])N[12](?![0-9])|FUEL|OIL|VIB|ALTITUDE|MACH|"
        r"(?<![A-Z0-9])(?:TAT|SAT|ALT)(?![A-Z0-9])|PHASE|AIRSPEED"
    )
    text_columns = catalog.drop(columns=["fields", "n_points"])
    matches = text_columns.astype("string").apply(
        lambda column: column.str.contains(keywords, case=False, na=False)
    )
    return catalog.loc[matches.any(axis=1)]
