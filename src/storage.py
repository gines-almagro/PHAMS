"""
storage.py
==========
Persist and retrieve a BasicMetricsSnapshot as a structured JSON file.
"""

from __future__ import annotations

import json
import os
from typing import Any, Dict

from models import (
    BasicMetricsSnapshot,
    ClassMetrics,
    PathMetrics,
)


class MetricsStorage:
    """Static helper class for JSON persistence of BasicMetricsSnapshot."""

    @staticmethod
    def save(snapshot: BasicMetricsSnapshot, path: str, indent: int = 2) -> None:
        os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
        data = MetricsStorage._snapshot_to_dict(snapshot)
        with open(path, "w", encoding="utf-8") as fh:
            json.dump(data, fh, indent=indent, ensure_ascii=False)
        print(f"[MetricsStorage] Saved → {path}")

    @staticmethod
    def load(path: str) -> BasicMetricsSnapshot:
        with open(path, "r", encoding="utf-8") as fh:
            data = json.load(fh)
        return MetricsStorage._dict_to_snapshot(data)

    @staticmethod
    def _snapshot_to_dict(s: BasicMetricsSnapshot) -> Dict[str, Any]:
        return {
            "ontology_iri": s.ontology_iri,
            "source_path":  s.source_path,
            "counts": {
                "C":     s.C_count,
                "CDP":   s.CDP_count,
                "Croot": s.C_root_count,
                "Cleaf": s.C_leaf_count,
                "Cthing": s.C_thing_count
            },
            "unified_classes": {
                iri: m.as_dict()
                for iri, m in s.unified_classes.items()
            }
        }

    @staticmethod
    def _dict_to_snapshot(data: Dict[str, Any]) -> BasicMetricsSnapshot:
        unified: Dict[str, ClassMetrics] = {}
        for iri, m in data.get("unified_classes", {}).items():
            raw_paths = m.pop("paths", [])
            m.pop("num_paths", None)
            paths = [
                PathMetrics(
                    leaf_iri   = iri,
                    path_index = p["path_index"],
                    length     = p["length"],
                    node_iris  = p["node_iris"],
                )
                for p in raw_paths
            ]
            unified[iri] = ClassMetrics(**m, paths=paths)
        
        return BasicMetricsSnapshot(
            unified_classes=unified,
            ontology_iri=data.get("ontology_iri"),
            source_path=data.get("source_path"),
        )

    @staticmethod
    def export_named_classes_csv(snapshot: BasicMetricsSnapshot, path: str) -> None:
        import csv
        os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
        headers = ["iri", "name", "is_thing", "is_named", "is_root", "is_leaf", 
                   "is_multi_inheritance", "sub", "sup", "pro", "att", "ind", "ann", 
                   "max_path", "num_paths"]
        with open(path, "w", newline="", encoding="utf-8") as fh:
            writer = csv.DictWriter(fh, fieldnames=headers)
            writer.writeheader()
            for iri, m in snapshot.unified_classes.items():
                row = {
                    "iri":               m.iri,
                    "name":              m.name,
                    "is_thing":          m.is_thing,
                    "is_named":          m.is_named,
                    "is_root":           m.is_root,
                    "is_leaf":           m.is_leaf,
                    "is_multi_inheritance": m.is_multi_inheritance,
                    "sub":               m.sub,
                    "sup":               m.sup,
                    "pro":               m.pro,
                    "att":               m.att,
                    "ind":               m.ind,
                    "ann":               m.ann,
                    "max_path":          m.max_path,
                    "num_paths":         m.num_paths,
                }
                writer.writerow(row)
        print(f"[MetricsStorage] CSV exported → {path}")