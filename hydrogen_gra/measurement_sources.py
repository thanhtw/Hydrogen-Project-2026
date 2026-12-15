"""Where each recorded variable comes from, and how often it is available.

Charts and tables name a variable through `label()`, so a reader always sees
whether a value is recorded continuously or comes from a laboratory analysis
made every ~2 days. Nothing here describes instruments or their placement.
"""

GAS = (
    "S1 H₂ content", "S1 CO₂ content", "S1 Biogas rate", "HPR",
    "S2 CH₄ content", "S2 H₂ content", "S2 CO₂ content", "S2 N₂ content",
    "S2 Biogas rate", "MPR",
)
LABORATORY = (
    "S1 VSS", "S1 Inlet sugar", "S1 Inlet COD", "S1 Outlet sugar", "S1 Outlet COD",
    "S1 Sugar removal", "S1 COD removal",
    "S2 VSS", "S2 Outlet sugar", "S2 Outlet COD", "S2 Sugar removal", "S2 COD removal",
)
SETTINGS = ("Molasses", "S2 HRT", "Antifoam")

SOURCES = {
    **{v: "Gas analyzer" for v in GAS},
    **{v: "Laboratory analysis" for v in LABORATORY},
    **{v: "Operating setting" for v in SETTINGS},
    "S1 pH": "pH analyzer", "S2 pH": "pH analyzer",
    "S1 ORP": "ORP analyzer", "S2 ORP": "ORP analyzer",
    "S1 Temperature": "Temperature analyzer", "S2 Temperature": "Temperature analyzer",
}


def source(variable):
    """What the value is read from, e.g. 'Gas analyzer'."""
    return SOURCES.get(variable, "not recorded")


def status(variable, online):
    """How often the variable is available."""
    if variable in SETTINGS:
        return "operating setting"
    return "recorded daily" if variable in online else "laboratory analysis (every ~2 days)"


def tag(variable, online=None):
    """Short availability tag for a chart label; empty when recorded daily."""
    if variable in SETTINGS:
        return "setting"
    if online is not None and variable not in online:
        return "laboratory"
    return ""


def label(variable, online=None, unit=""):
    """Chart label: 'S1 Outlet COD (mg/L)  [laboratory]'."""
    name = f"{variable} ({unit})" if unit else variable
    mark = tag(variable, online)
    return f"{name}  [{mark}]" if mark else name
