"""Per-scale settings of the feature-focus step: which worksheet columns hold
each signal, which run and operating periods to use, and which signals are
daily signals, laboratory analyses or operating settings.

Lab scale   : 2 L + 2 L reactors, one 81-day run (Data.xlsx / Data-v2 "Lab scale (2L)").
Pilot scale : 60 L + 550 L reactors (working volumes back-calculated from the
              L/d and L/L/d production columns), a failed 5-day start followed
              by the official 29-day run ("正式啟動", stage-1 remark).
Every period boundary and setting change is checked against its workbook
remark at run time (feature_focus.check_periods).
"""

from dataclasses import dataclass, field

# Source columns by header text (after data.corrected_header), so column
# letters may move. A tuple lists accepted spellings.
LAB_STAGE1 = {
    "S1 pH": "pH",
    "S1 ORP": "ORP (mV)",
    "S1 H₂ content": ("H2 conetnt (%)", "H2 content (%)"),
    "S1 CO₂ content": ("CO2 conetnt (%)", "CO2 content (%)"),
    "S1 Biogas rate": "biogas production rate (L/d)",
    "HPR": "Hydrogen production rate (L/L/d)",
    "S1 Inlet sugar": "In total sugar (g/L)",
    "S1 Outlet sugar": "Out total sugar (g/L)",
    "S1 Sugar removal": "Total sugar removal (%)",
    "S1 Inlet COD": "In COD (g/L)",
    "S1 Outlet COD": "Out COD (g/L)",
    "S1 COD removal": "Total COD (%)",
}
LAB_STAGE2 = {
    "S2 pH": "pH",
    "S2 ORP": "ORP (mV)",
    "S2 CH₄ content": ("CH4 content (%)", "CH4 conetnt (%)"),
    "S2 H₂ content": ("H2 content (%)", "H2 conetnt (%)"),
    "S2 CO₂ content": ("CO2 content (%)", "CO2 conetnt (%)"),
    "S2 N₂ content": "Nitrogen concentration (%)",
    "S2 Biogas rate": "biogas production rate (L/d)",
    "MPR": "Methane production rate (L/L/d)",
    "S2 HRT": "HRT(hr)",
    "S2 Outlet sugar": "Out total sugar (g/L)",
    "S2 Sugar removal": "Total sugar removal (%)",
    "S2 Outlet COD": "Out COD (g/L)",
    "S2 COD removal": "Total COD (%)",
}
PILOT_STAGE1 = {
    "S1 pH": "pH",
    "S1 ORP": "ORP (mV)",
    "S1 H₂ content": ("H2 conetnt (%)", "H2 content (%)"),  # workbook: "CH4 conetnt"
    "S1 Biogas rate": "biogas production rate (L/d)",
    "HPR": "Hydrogen production rate (L/L/d)",  # workbook: "Methane production rate"
    "S1 Temperature": "Temp",
    "S1 VSS": "VSS (mg/L)",
    "S1 Inlet sugar": "In total sugar (g/L)",
    "S1 Outlet sugar": "Out total sugar (g/L)",
    "S1 Sugar removal": "Total sugar removal (%)",
    "S1 Inlet COD": "In COD (g/L)",
    "S1 Outlet COD": "Out COD (g/L)",
    "S1 COD removal": "Total COD (%)",
}
PILOT_STAGE2 = {
    "S2 pH": "pH",
    "S2 ORP": "ORP (mV)",
    "S2 CH₄ content": ("CH4 conetnt (%)", "CH4 content (%)"),
    "S2 Biogas rate": "biogas production rate (L/d)",
    "MPR": "Methane production rate (L/L/d)",
    "S2 Temperature": "Temp",
    "S2 VSS": "VSS (mg/L)",
    "S2 Outlet sugar": "Out total sugar (g/L)",
    "S2 Sugar removal": "Total sugar removal (%)",
    "S2 Outlet COD": "Out COD (g/L)",
    "S2 COD removal": "Total COD (%)",
}
ASSAYS = [
    "S1 Outlet sugar",
    "S1 Sugar removal",
    "S1 Outlet COD",
    "S1 COD removal",
    "S2 Outlet COD",
    "S2 COD removal",
]
TARGET_COMPONENTS = {"HPR": {"S1 H₂ content"}, "MPR": {"S2 CH₄ content"}}


@dataclass(frozen=True)
class Scale:
    key: str
    name: str
    volumes_L: tuple
    stage1: dict
    stage2: dict
    run: str  # "only": exactly one run; "last": the official (last) run
    periods: list  # (name, first day, last day, (stage, day, remark text) | None)
    short: dict
    settings: dict  # name -> [(first day, value)], derived from remarks
    setting_unit: dict
    setting_evidence: list  # (stage, day, remark text, label)
    changes: list  # (label, day, targets)
    online: list
    range_variables: dict
    split_day: int  # chronological assay-estimate test: calibrate on days <= split_day
    late_day: int  # "late" days for the high-production timing check
    period_columns: dict  # output column -> (variable, aggregation)
    timeline_note: str
    notes: list = field(default_factory=list)
    measured_settings: tuple = ()  # settings read from a worksheet column

    @property
    def setting_names(self):
        return [*self.settings, *self.measured_settings]


LAB = Scale(
    key="lab_scale",
    name="Lab scale (2 L + 2 L)",
    volumes_L=(2, 2),
    stage1=LAB_STAGE1,
    stage2=LAB_STAGE2,
    run="only",
    periods=[
        ("Start-up, 0 % molasses", 0, 12, None),
        ("S2 HRT 144 h", 13, 19, (2, 13, "減緩HRT")),
        ("20 % molasses", 20, 36, (2, 20, "恢復HRT")),
        ("40 % molasses", 37, 50, (1, 37, "40%糖蜜")),
        ("60 % molasses, S1 pH ≈ 6", 51, 65, (1, 51, "60%糖蜜")),
        ("Feed-line fault", 66, 68, (1, 67, "更換進料管線")),
        ("60 % molasses, S1 pH 5.5", 69, 80, (1, 69, "pH改5.5")),
    ],
    short={
        "Start-up, 0 % molasses": "0 %",
        "S2 HRT 144 h": "HRT\n144 h",
        "20 % molasses": "20 %",
        "40 % molasses": "40 %",
        "60 % molasses, S1 pH ≈ 6": "60 %\npH 6",
        "Feed-line fault": "fault",
        "60 % molasses, S1 pH 5.5": "60 %\npH 5.5",
    },
    settings={"Molasses": [(0, 0.0), (15, 20.0), (37, 40.0), (51, 60.0)]},
    setting_unit={"Molasses": "%"},
    setting_evidence=[
        (1, 15, "20%糖蜜", "20 % molasses"),
        (1, 37, "40%糖蜜", "40 % molasses"),
        (1, 51, "60%糖蜜", "60 % molasses"),
    ],
    changes=[
        ("S2 HRT 60 → 144 h", 13, ["MPR"]),
        ("S2 HRT 144 → 64 h", 20, ["MPR"]),
        ("Molasses 20 → 40 %", 37, ["HPR", "MPR"]),
        ("Molasses 40 → 60 %", 51, ["HPR", "MPR"]),
        ("Feed-line fault", 66, ["HPR", "MPR"]),
        ("S1 pH 6 → 5.5", 69, ["HPR", "MPR"]),
    ],
    online=[
        "S1 pH", "S1 ORP", "S1 H₂ content", "S1 CO₂ content", "S1 Biogas rate", "HPR",
        "S2 pH", "S2 ORP", "S2 CH₄ content", "S2 H₂ content", "S2 CO₂ content",
        "S2 N₂ content", "S2 Biogas rate", "MPR",
    ],
    range_variables={
        "HPR": [
            "S1 pH", "S1 ORP", "S1 H₂ content", "S1 CO₂ content", "S1 Sugar removal",
            "S1 COD removal", "S1 Outlet sugar", "S1 Outlet COD", "S1 Inlet sugar",
            "S1 Inlet COD", "Molasses",
        ],
        "MPR": [
            "S2 pH", "S2 ORP", "S2 CH₄ content", "S2 CO₂ content", "S2 COD removal",
            "S2 Sugar removal", "S2 Outlet COD", "S2 HRT", "S1 Outlet COD",
            "S1 Outlet sugar", "S1 pH", "HPR", "Molasses",
        ],
    },
    split_day=65,
    late_day=50,
    period_columns={
        "molasses_percent": ("Molasses", "last"),
        "S1_pH_mean": ("S1 pH", "mean"),
        "S2_HRT_h": ("S2 HRT", "median"),
    },
    timeline_note="labels = operating condition (molasses % in feed)",
    measured_settings=("S2 HRT",),
)

PILOT = Scale(
    key="pilot_scale",
    name="Pilot scale (60 L + 550 L)",
    volumes_L=(60, 550),
    stage1=PILOT_STAGE1,
    stage2=PILOT_STAGE2,
    run="last",
    periods=[
        ("Start-up, lid leaks", 0, 11, (1, 0, "正式啟動")),
        ("Sealed, antifoam 0.25 ml/L", 12, 21, (1, 11, "產氫槽漏液問氣確認處理完成")),
        ("Antifoam 0.05 ml/L", 22, 28, (1, 22, "0.05ml/L")),
    ],
    short={
        "Start-up, lid leaks": "start-up,\nleaks",
        "Sealed, antifoam 0.25 ml/L": "sealed,\nantifoam 0.25",
        "Antifoam 0.05 ml/L": "antifoam\n0.05",
    },
    settings={"Antifoam": [(0, 0.0), (4, 0.25), (22, 0.05)]},
    setting_unit={"Antifoam": "ml/L"},
    setting_evidence=[
        (1, 4, "消泡劑 0.25 ml/L", "antifoam 0.25 ml/L"),
        (1, 22, "0.05ml/L", "antifoam 0.05 ml/L"),
        (1, 26, "未加緩衝劑", "no NaHCO₃ buffer"),
    ],
    changes=[
        ("Lids sealed (leaks fixed)", 12, ["HPR", "MPR"]),
        ("Antifoam 0.25 → 0.05 ml/L", 22, ["HPR", "MPR"]),
        ("No NaHCO₃ buffer", 26, ["HPR", "MPR"]),
    ],
    online=[
        "S1 pH", "S1 ORP", "S1 H₂ content", "S1 Biogas rate", "HPR", "S1 Temperature",
        "S2 pH", "S2 ORP", "S2 CH₄ content", "S2 Biogas rate", "MPR", "S2 Temperature",
    ],
    range_variables={
        "HPR": [
            "S1 pH", "S1 ORP", "S1 H₂ content", "S1 Temperature", "S1 VSS",
            "S1 Sugar removal", "S1 COD removal", "S1 Outlet sugar", "S1 Outlet COD",
            "S1 Inlet COD", "Antifoam",
        ],
        "MPR": [
            "S2 pH", "S2 ORP", "S2 CH₄ content", "S2 Temperature", "S2 VSS",
            "S2 COD removal", "S2 Sugar removal", "S2 Outlet COD", "S1 Outlet COD",
            "S1 Outlet sugar", "S1 pH", "HPR", "Antifoam",
        ],
    },
    split_day=20,
    late_day=14,
    period_columns={
        "antifoam_ml_per_L": ("Antifoam", "last"),
        "S1_pH_mean": ("S1 pH", "mean"),
        "S2_pH_mean": ("S2 pH", "mean"),
    },
    timeline_note="labels = operating condition (lid sealing, antifoam dose)",
    notes=[
        "The failed 5-day start before the official start (motors broken, batch culture) is excluded.",
        "Stage-1 'CH4 conetnt' / 'Methane production rate' headers are read as H2 content / HPR.",
        "Inlet sugar is constant (20 g/L), so it carries no day-to-day information and is not ranked.",
    ],
)

SCALES = {LAB.key: LAB, PILOT.key: PILOT}
