"""
main.py
=======
Command-line entry point for the ontology basic-metrics extractor.

Usage
-----
    python main.py path/to/ontology.owl
    python main.py path/to/ontology.owl --output output/metrics.json
    python main.py path/to/ontology.owl --output output/metrics.json --csv output/metrics.csv
    python main.py path/to/ontology.owl --verbose
"""

import argparse
import logging
import sys
import time

from basic_metrics import BasicMetricsExtractor
from storage import MetricsStorage
from loader import OntologyLoader



def parse_args(argv=None):
    parser = argparse.ArgumentParser(
        prog="ontology_metrics",
        description="Extract basic ontology metrics from an OWL file.",
    )
    parser.add_argument(
        "owl_file",
        help="Path or URL of the OWL ontology file.",
    )
    parser.add_argument(
        "--output", "-o",
        default="output/metrics.json",
        help="Destination JSON file for the metrics snapshot (default: output/metrics.json).",
    )
    parser.add_argument(
        "--csv",
        default=None,
        help="Optional: also export the named-class table as a CSV file.",
    )
    parser.add_argument(
        "--verbose", "-v",
        action="store_true",
        help="Enable DEBUG-level logging.",
    )
    return parser.parse_args(argv)


def main(argv=None):
    inicio = time.time()
    args = parse_args(argv)

    log_level = logging.DEBUG if args.verbose else logging.INFO
    logging.basicConfig(
        level=log_level,
        format="%(levelname)-8s %(name)s  %(message)s",
    )

    # 1. Load ontology
    print(f"\n[1/3] Loading ontology: {args.owl_file}")
    try:
        loader = OntologyLoader(args.owl_file)
        print(f"      IRI : {loader.ontology_iri}")
        print(f"      Named classes found : {len(loader.named_classes())}")
    except Exception as exc:
        print(f"ERROR: Could not load ontology — {exc}", file=sys.stderr)
        sys.exit(1)

    # 2. Extract metrics
    print("\n[2/3] Extracting basic metrics …")
    extractor = BasicMetricsExtractor(loader)
    snapshot  = extractor.extract()
    print(snapshot.summary())

    # 3. Save
    print(f"\n[3/3] Saving metrics …")
    MetricsStorage.save(snapshot, args.output)

    if args.csv:
        MetricsStorage.export_named_classes_csv(snapshot, args.csv)

    print("\nDone.")
    print(f"Total execution time: {time.time() - inicio:.2f} seconds.")
    return snapshot


if __name__ == "__main__":
    main()
