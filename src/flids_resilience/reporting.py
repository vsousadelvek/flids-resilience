"""Filesystem reporting for controlled experiment runs."""

from __future__ import annotations

from pathlib import Path
from typing import Any, Mapping

from .utils import (
    ensure_directory,
    json_safe,
    read_json,
    slugify,
    utc_timestamp,
    write_csv,
    write_json,
    write_yaml_file,
)


def create_run_directory(output_root: str | Path, experiment_name: str) -> Path:
    root = ensure_directory(output_root)
    base = f"{utc_timestamp()}-{slugify(experiment_name)}"
    candidate = root / base
    suffix = 1
    while candidate.exists():
        suffix += 1
        candidate = root / f"{base}-{suffix}"
    candidate.mkdir(parents=True)
    return candidate


def round_csv_row(record: Mapping[str, Any], mode: str) -> dict[str, Any]:
    detection = record.get("detection", {})
    stealth = record.get("stealth", {})
    aggregation = record.get("aggregation", {})
    return {
        "mode": mode,
        "round": record.get("round"),
        "num_participants": len(record.get("participating_client_ids", [])),
        "compromised_participants": len(record.get("compromised_participant_ids", [])),
        "accuracy": record.get("clean_accuracy"),
        "macro_f1": record.get("clean_macro_f1"),
        "weighted_f1": record.get("clean_weighted_f1"),
        "bsr": record.get("bsr"),
        "mean_train_loss": record.get("mean_train_loss"),
        "detection_precision": detection.get("precision"),
        "detection_recall": detection.get("recall"),
        "detection_false_positive_rate": detection.get("false_positive_rate"),
        "detection_flagged": detection.get("flagged"),
        "stealth_mean_normalized_l2": stealth.get("mean_normalized_l2_distance"),
        "stealth_mean_cosine_distance": stealth.get("mean_cosine_distance"),
        "aggregation_method": aggregation.get("method"),
    }


def client_metrics_rows(summary: Mapping[str, Any]) -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    client_metrics = summary.get("attack", {}).get("client_metrics", {})
    for client_id, metrics in sorted(client_metrics.items(), key=lambda item: int(item[0])):
        rows.append(
            {
                "client_id": client_id,
                "accuracy": metrics.get("accuracy"),
                "macro_f1": metrics.get("macro_f1"),
                "weighted_f1": metrics.get("weighted_f1"),
                "support": metrics.get("support"),
                "test_class_counts": metrics.get("class_counts"),
                "train_class_counts": metrics.get("train_class_counts"),
            }
        )
    return rows


def write_experiment_outputs(
    run_dir: str | Path,
    config: Mapping[str, Any],
    summary: Mapping[str, Any],
) -> dict[str, str]:
    """Write canonical JSON, JSONL-compatible sources, CSV tables, and config."""
    run_dir = ensure_directory(run_dir)
    write_yaml_file(config, run_dir / "config_resolved.yaml")
    write_json(summary, run_dir / "summary.json")

    attack_records = summary.get("attack", {}).get("rounds", [])
    write_json(attack_records, run_dir / "round_metrics.json")
    write_csv([round_csv_row(record, "attack") for record in attack_records], run_dir / "round_metrics.csv")

    baseline = summary.get("baseline")
    if baseline:
        baseline_records = baseline.get("rounds", [])
        write_json(baseline_records, run_dir / "baseline_round_metrics.json")
        write_csv(
            [round_csv_row(record, "baseline") for record in baseline_records],
            run_dir / "baseline_round_metrics.csv",
        )

    write_csv(client_metrics_rows(summary), run_dir / "client_metrics.csv")
    write_json(summary.get("dataset", {}), run_dir / "dataset_profile.json")
    return {
        "run_dir": str(run_dir),
        "summary": str(run_dir / "summary.json"),
        "round_metrics_csv": str(run_dir / "round_metrics.csv"),
        "client_metrics_csv": str(run_dir / "client_metrics.csv"),
    }


def _summary_row(path: Path, data: Mapping[str, Any]) -> dict[str, Any]:
    attack = data.get("attack", {})
    final = attack.get("final", {})
    clean = final.get("clean", {})
    backdoor = final.get("backdoor", {})
    cad = data.get("cad", {})
    detection = attack.get("detection_overall", {})
    stealth = attack.get("stealth_overall", {})
    communication = attack.get("communication", {})
    config = data.get("config_snapshot", {})
    return {
        "run_dir": str(path.parent),
        "experiment": data.get("experiment_name"),
        "seed": config.get("experiment", {}).get("seed"),
        "partition": config.get("federation", {}).get("partition"),
        "dirichlet_alpha": config.get("federation", {}).get("dirichlet_alpha"),
        "aggregator": config.get("aggregation", {}).get("name"),
        "attack_enabled": config.get("attack", {}).get("enabled"),
        "attack_strategy": config.get("attack", {}).get("strategy"),
        "compromised_clients": config.get("attack", {}).get("compromised_clients"),
        "rounds": config.get("federation", {}).get("rounds"),
        "final_accuracy": clean.get("accuracy"),
        "final_macro_f1": clean.get("macro_f1"),
        "final_weighted_f1": clean.get("weighted_f1"),
        "final_bsr": backdoor.get("bsr"),
        "cad_accuracy": cad.get("accuracy_drop"),
        "cad_macro_f1": cad.get("macro_f1_drop"),
        "detection_precision": detection.get("precision"),
        "detection_recall": detection.get("recall"),
        "detection_false_positive_rate": detection.get("false_positive_rate"),
        "stealth_mean_normalized_l2": stealth.get("mean_normalized_l2_distance"),
        "communication_total_bytes": communication.get("total_bytes"),
    }


def aggregate_run_summaries(
    runs_dir: str | Path,
    output_dir: str | Path | None = None,
) -> dict[str, Any]:
    """Aggregate summary files produced by independent experiment runs."""
    runs_dir = Path(runs_dir)
    summary_paths = sorted(runs_dir.glob("*/summary.json"))
    if not summary_paths:
        raise FileNotFoundError(f"no summary.json files found below {runs_dir}")
    rows: list[dict[str, Any]] = []
    summaries: list[dict[str, Any]] = []
    for path in summary_paths:
        data = read_json(path)
        rows.append(_summary_row(path, data))
        summaries.append({"run_dir": str(path.parent), "summary": json_safe(data)})

    destination = ensure_directory(output_dir or (runs_dir / "aggregate"))
    csv_path = destination / "aggregate_summary.csv"
    json_path = destination / "aggregate_summary.json"
    write_csv(rows, csv_path)
    write_json({"rows": rows, "run_count": len(rows)}, json_path)
    return {
        "run_count": len(rows),
        "csv": str(csv_path),
        "json": str(json_path),
        "rows": rows,
    }
