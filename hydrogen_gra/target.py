"""Find observed feature profiles predicted to approach a desired Label.

Jointly observed development profiles are retained rather than inventing arbitrary
independent settings for correlated gas, pH, sugar and COD measurements. These
are candidates for experimental verification, not a causal process controller.
"""

import argparse
from pathlib import Path
import joblib
import numpy as np
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from .names import feature_name


def find_profiles(artifact_folder, target, count=5):
    artifact_folder = Path(artifact_folder)
    model = joblib.load(artifact_folder / "selected_model.joblib")
    if model["mode"] != "current_observation":
        raise ValueError(
            "Target setting requires a current_observation model, not lagged or chained inputs"
        )
    profiles = joblib.load(artifact_folder / "observed_candidate_profiles.joblib")
    if not np.isfinite(target) or target < 0:
        raise ValueError("Target production rate must be finite and nonnegative")
    profiles = profiles.dropna().copy()
    if profiles.empty:
        raise ValueError(
            "No fully observed development profile is available for target setting"
        )
    profiles["distance_to_target"] = abs(profiles.predicted_label - target)
    return model, profiles.sort_values("distance_to_target").head(count)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("artifact_folder", type=Path)
    parser.add_argument(
        "--target", type=float, required=True, help="Desired Label in L/L/d"
    )
    parser.add_argument("--count", type=int, default=5)
    parser.add_argument(
        "--output", type=Path, default=Path("results/images/target_profiles")
    )
    args = parser.parse_args()
    if args.count < 1:
        parser.error("--count must be positive")
    artifact, profiles = find_profiles(args.artifact_folder, args.target, args.count)
    args.output.mkdir(parents=True, exist_ok=True)
    # Each profile is one table image with original feature values and units.
    feature_names = [
        c
        for c in profiles
        if c
        not in ["predicted_label", "observed_label", "excel_row", "distance_to_target"]
    ]
    for number, (_, profile) in enumerate(profiles.iterrows(), 1):
        rows = [
            [
                feature_name(name),
                f"{profile[name]:.5g}"
                if np.isfinite(profile[name])
                else "Not observed (model imputes)",
            ]
            for name in feature_names
        ]
        fig, ax = plt.subplots(figsize=(10, max(5, len(rows) * 0.35)))
        ax.axis("off")
        table = ax.table(
            cellText=rows,
            colLabels=["Experimental feature", "Observed value"],
            cellLoc="left",
            loc="center",
            colWidths=[0.72, 0.28],
        )
        table.auto_set_font_size(False)
        table.set_fontsize(10)
        table.scale(1, 1.5)
        for (r, _), cell in table.get_celld().items():
            cell.set_facecolor(
                "#028090" if r == 0 else ("#F1F5F9" if r % 2 else "white")
            )
            cell.set_edgecolor("white")
            if r == 0:
                cell.set_text_props(color="white", weight="bold")
        ax.set_title(
            f'{artifact["sheet"]} | target {args.target:g} L/L/d\n'
            f'Candidate {number}: predicted {profile.predicted_label:.3f}; '
            f'observed {profile.observed_label:.3f} L/L/d\n'
            f'Original Excel row {int(profile.excel_row)}; verify experimentally',
            fontsize=12,
        )
        fig.tight_layout()
        fig.savefig(
            args.output / f"candidate_{number}.png", dpi=220, bbox_inches="tight"
        )
        plt.close(fig)
        print(
            f"Candidate {number}: Excel row {int(profile.excel_row)}, predicted {profile.predicted_label:.4f}, target gap {profile.distance_to_target:.4f}"
        )
    all_profiles = joblib.load(
        args.artifact_folder / "observed_candidate_profiles.joblib"
    ).dropna()
    low, high = all_profiles.predicted_label.min(), all_profiles.predicted_label.max()
    if args.target < low or args.target > high:
        print(
            f"Target is outside the observed-profile prediction range [{low:.4f}, {high:.4f}] L/L/d; no attaining profile was found."
        )
    print(
        "This searches observed development profiles; it does not guarantee attainment or establish a causal optimum."
    )


if __name__ == "__main__":
    main()
