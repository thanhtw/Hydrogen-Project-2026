"""Readable experimental names; raw workbook keys remain unchanged internally."""

import re


def feature_name(key):
    if key == "phase1_predicted_label":
        return "Predicted Hydrogen production rate (L/L/day), stage 1"
    if key.startswith("previous: "):
        return "Previous-day " + feature_name(key[len("previous: ") :])
    name = re.sub(r"^[A-Z]+:\s*", "", str(key)).strip()
    names = {
        "ΔpH1_normalization": "Daily pH change (×100)",
        "ΔpH2_normalization": "Reference-pH deviation (×100)",
        "ΔpH1": "Daily pH change",
        "ΔpH2": "Reference-pH deviation",
        "ΔORP": "Daily oxidation–reduction potential change (mV)",
        "ORP (mV)": "Oxidation–reduction potential (mV)",
        "Total COD (%)": "COD removal (%)",
        "Residual COD (%)": "Residual COD (%)",
    }
    if name in names:
        return names[name]
    name = name.replace("conetnt", "content").replace("(L/L/d)", "(L/L/day)")
    for gas, expanded in [
        ("CH4", "Methane"),
        ("CO2", "Carbon dioxide"),
        ("H2", "Hydrogen"),
    ]:
        name = name.replace(
            "Δ" + gas + " content", "Daily " + expanded.lower() + " content change"
        )
        name = name.replace(gas + " content", expanded + " content")
    return name


def label_name(key):
    return feature_name(key)


def dataset_name(title):
    return (
        title.replace("_", " — ")
        .replace("1st stage", "stage 1")
        .replace("2nd stage", "stage 2")
    )


def chart_feature_name(key):
    """Concise figure labels; preserve full names/units in source metadata."""
    raw = re.sub(r"^[A-Z]+:\s*", "", str(key)).strip()
    aliases = {
        "ΔpH1_normalization": "ΔpH1",
        "ΔpH2_normalization": "ΔpH2",
        "ΔpH1": "ΔpH1",
        "ΔpH2": "ΔpH2",
        "ΔORP": "ΔORP",
        "ORP (mV)": "ORP",
        "Total COD (%)": "COD removal",
        "Residual COD (%)": "Residual COD",
        "Residual total sugar (%)": "Residual sugar",
        "Total sugar removal (%)": "Sugar removal",
    }
    if raw in aliases:
        return aliases[raw]
    name = re.sub(r"\s*\([^)]*\)", "", raw).replace("conetnt", "content")
    return name.replace("CH4", "CH₄").replace("CO2", "CO₂").replace("H2", "H₂").strip()


def chart_target_name(key):
    """Production response without parenthesized units or column identifiers."""
    return re.sub(r"\s*\([^)]*\)", "", label_name(key)).strip()
