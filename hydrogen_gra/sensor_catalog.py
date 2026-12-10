"""Which physical sensor (or analyser) delivers each variable of the
sensor-design step, where it sits, and whether it is online today.

Every table and chart of the sensor-design step names variables through
`label()` so the sensor is always visible next to the measured quantity.
Removal percentages need the upstream and the downstream analyser.
"""

SENSORS = {
    "S1 pH": ["S1 pH probe"],
    "S1 ORP": ["S1 ORP probe"],
    "S1 H₂ content": ["S1 gas analyser + flow meter"],
    "S1 CO₂ content": ["S1 gas analyser + flow meter"],
    "S1 Biogas rate": ["S1 gas analyser + flow meter"],
    "HPR": ["S1 gas analyser + flow meter"],
    "S1 Temperature": ["S1 temperature probe"],
    "S1 VSS": ["S1 biomass (VSS) sensor"],
    "S1 Inlet sugar": ["Feed COD/sugar analyser"],
    "S1 Inlet COD": ["Feed COD/sugar analyser"],
    "S1 Outlet sugar": ["Between-stage COD/sugar analyser"],
    "S1 Outlet COD": ["Between-stage COD/sugar analyser"],
    "S1 Sugar removal": ["Feed COD/sugar analyser", "Between-stage COD/sugar analyser"],
    "S1 COD removal": ["Feed COD/sugar analyser", "Between-stage COD/sugar analyser"],
    "S2 pH": ["S2 pH probe"],
    "S2 ORP": ["S2 ORP probe"],
    "S2 CH₄ content": ["S2 gas analyser + flow meter"],
    "S2 H₂ content": ["S2 gas analyser + flow meter"],
    "S2 CO₂ content": ["S2 gas analyser + flow meter"],
    "S2 N₂ content": ["S2 gas analyser + flow meter"],
    "S2 Biogas rate": ["S2 gas analyser + flow meter"],
    "MPR": ["S2 gas analyser + flow meter"],
    "S2 Temperature": ["S2 temperature probe"],
    "S2 VSS": ["S2 biomass (VSS) sensor"],
    "S2 Outlet sugar": ["S2 outlet COD/sugar analyser"],
    "S2 Outlet COD": ["S2 outlet COD/sugar analyser"],
    "S2 Sugar removal": ["Between-stage COD/sugar analyser", "S2 outlet COD/sugar analyser"],
    "S2 COD removal": ["Between-stage COD/sugar analyser", "S2 outlet COD/sugar analyser"],
}
# Operating settings are not measured by a sensor.
SETTING_SOURCE = {
    "Molasses": "feed recipe (setting)",
    "S2 HRT": "S2 feed pump (setting)",
    "Antifoam": "antifoam dosing (setting)",
}
SENSOR_LOCATION = {
    "S1 pH probe": "stage-1 reactor",
    "S1 ORP probe": "stage-1 reactor",
    "S1 gas analyser + flow meter": "stage-1 gas line",
    "Feed COD/sugar analyser": "stage-1 inlet, feed",
    "Between-stage COD/sugar analyser": "stage-1 outlet / stage-2 inlet",
    "S2 pH probe": "stage-2 reactor",
    "S2 ORP probe": "stage-2 reactor",
    "S2 gas analyser + flow meter": "stage-2 gas line",
    "S2 outlet COD/sugar analyser": "stage-2 outlet",
    "S1 temperature probe": "stage-1 reactor",
    "S2 temperature probe": "stage-2 reactor",
    "S1 biomass (VSS) sensor": "stage-1 reactor",
    "S2 biomass (VSS) sensor": "stage-2 reactor",
}
# Short tags for chart labels.
SHORT = {
    "S1 pH probe": "S1 pH probe",
    "S1 ORP probe": "S1 ORP probe",
    "S1 gas analyser + flow meter": "S1 gas sensor",
    "Feed COD/sugar analyser": "feed analyser",
    "Between-stage COD/sugar analyser": "between-stage analyser",
    "S2 pH probe": "S2 pH probe",
    "S2 ORP probe": "S2 ORP probe",
    "S2 gas analyser + flow meter": "S2 gas sensor",
    "S2 outlet COD/sugar analyser": "S2 outlet analyser",
    "S1 temperature probe": "S1 temp probe",
    "S2 temperature probe": "S2 temp probe",
    "S1 biomass (VSS) sensor": "S1 VSS sensor",
    "S2 biomass (VSS) sensor": "S2 VSS sensor",
}


def sensor(variable):
    """Full sensor name(s) for a variable, e.g. 'S1 ORP probe'."""
    if variable in SETTING_SOURCE:
        return SETTING_SOURCE[variable]
    return " + ".join(SENSORS.get(variable, ["no sensor"]))


def location(variable):
    return " + ".join(dict.fromkeys(SENSOR_LOCATION[s] for s in SENSORS.get(variable, []))) or "operator setting"


def status(variable, online):
    if variable in SETTING_SOURCE:
        return "operating setting"
    return "online sensor" if variable in online else "lab assay now (proposed online analyser)"


def tag(variable, online=None):
    """Short sensor tag; lab-only analysers are marked as proposed."""
    if variable in SETTING_SOURCE:
        return "setting"
    names = SENSORS.get(variable, [])
    text = " + ".join(SHORT[s] for s in names) if names else "no sensor"
    if online is not None and variable not in online:
        text += ", lab now"
    return text


def label(variable, online=None, unit=""):
    """Chart label: 'S1 ORP (mV)  [S1 ORP probe]'."""
    name = f"{variable} ({unit})" if unit else variable
    return f"{name}  [{tag(variable, online)}]"
