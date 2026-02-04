#!/usr/bin/env python3
"""Create a Kubernetes Pod from command-line arguments."""

import argparse
from typing import List, Optional

from kubernetes import client, config


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Create a Kubernetes Pod.")
    parser.add_argument("--name", required=True, help="Pod name")
    parser.add_argument("--image", required=True, help="Container image")
    parser.add_argument("--namespace", default="default", help="Kubernetes namespace")
    parser.add_argument(
        "--command",
        nargs="*",
        default=None,
        help="Command to run in the container (space-separated)",
    )
    parser.add_argument(
        "--label",
        action="append",
        default=[],
        help="Labels in key=value format (repeatable)",
    )
    parser.add_argument(
        "--context",
        default=None,
        help="Kubeconfig context to use",
    )
    parser.add_argument(
        "--kubeconfig",
        default=None,
        help="Path to kubeconfig file",
    )
    parser.add_argument(
        "--in-cluster",
        action="store_true",
        help="Use in-cluster Kubernetes configuration",
    )
    return parser.parse_args()


def parse_labels(raw_labels: List[str]) -> dict:
    labels = {}
    for item in raw_labels:
        if "=" not in item:
            raise ValueError(f"Invalid label '{item}'. Expected key=value format.")
        key, value = item.split("=", 1)
        labels[key] = value
    return labels


def load_config(in_cluster: bool, kubeconfig: Optional[str], context: Optional[str]) -> None:
    if in_cluster:
        config.load_incluster_config()
    else:
        config.load_kube_config(config_file=kubeconfig, context=context)


def build_pod(name: str, image: str, command: Optional[List[str]], labels: dict) -> client.V1Pod:
    container = client.V1Container(
        name=f"{name}-container",
        image=image,
        command=command,
    )
    spec = client.V1PodSpec(containers=[container], restart_policy="Never")
    metadata = client.V1ObjectMeta(name=name, labels=labels)
    return client.V1Pod(api_version="v1", kind="Pod", metadata=metadata, spec=spec)


def main() -> None:
    args = parse_args()
    labels = parse_labels(args.label)
    load_config(args.in_cluster, args.kubeconfig, args.context)

    pod = build_pod(args.name, args.image, args.command, labels)
    api = client.CoreV1Api()
    response = api.create_namespaced_pod(namespace=args.namespace, body=pod)
    print(
        f"Created pod '{response.metadata.name}' in namespace '{response.metadata.namespace}'."
    )


if __name__ == "__main__":
    main()
