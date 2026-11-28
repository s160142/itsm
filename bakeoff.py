"""Build a per-scanner confusion matrix from SARIF and labelled defects (CI-SPEC.md P-14..P-24)."""
# ai-generated: 50% - implementation drafted from the published Lab 5 CI-SPEC.md

from __future__ import annotations

import argparse
import json
import re
import sys
from urllib.parse import unquote


CLASS_CWES = {
    "secret": {259, 260, 321, 798},
    "injection": {74, 77, 78, 79, 80, 88, 89, 90, 91, 94, 95, 96, 611, 776, 917, 943, 1336},
    "deserialization": {502},
    "weak-crypto": {261, 326, 327, 328, 330, 331, 338, 759, 760, 916},
    "insecure-transport": {295, 297, 319, 322, 757},
    "path-traversal": {22, 23, 35, 36, 73},
    "ssrf": {918},
    "vulnerable-dependency": {937, 1035, 1104, 1395},
    "misconfiguration": {16, 215, 250, 489, 668, 732, 1188},
    "access-control": {284, 285, 639, 862, 863},
}
SEMGREP_NAMES = {
    "semgrep",
    "semgrep oss",
    "semgrep ce",
    "semgrep community edition",
    "semgrep pro",
}
CWE_PATTERN = re.compile(r"(?<![A-Za-z0-9])CWE-([0-9]+)", re.IGNORECASE | re.ASCII)
TOKEN_PATTERN = re.compile(r"[A-Za-z0-9._-]+")


def _array(value: object) -> list:
    return value if isinstance(value, list) else []


def _tool_id(run: dict) -> str:
    tool = run.get("tool")
    driver = tool.get("driver") if isinstance(tool, dict) else None
    name = driver.get("name") if isinstance(driver, dict) else None
    if not isinstance(name, str):
        return "unknown"

    name = name.strip().lower()
    if name in {"trivy", "grype", "osv-scanner", "gitleaks"}:
        return name
    if name in SEMGREP_NAMES:
        return "semgrep"
    return re.sub(r"[^a-z0-9]+", "-", name).strip("-") or "unknown"


def _rule_for(result: dict, rules: list) -> dict | None:
    rule_id = result.get("ruleId")
    if rule_id is None:
        return None
    for rule in rules:
        if isinstance(rule, dict) and rule.get("id") == rule_id:
            return rule
    return None


def _string_tags(owner: dict | None) -> list[str]:
    if owner is None:
        return []
    properties = owner.get("properties")
    tags = properties.get("tags") if isinstance(properties, dict) else None
    return [tag for tag in _array(tags) if isinstance(tag, str)]


def _result_classes(result: dict, rule: dict | None, tool_id: str) -> set[str]:
    properties = result.get("properties")
    direct_class = properties.get("class") if isinstance(properties, dict) else None
    if isinstance(direct_class, str) and direct_class in CLASS_CWES:
        return {direct_class}

    if tool_id == "gitleaks":
        return {"secret"}
    if tool_id in {"grype", "osv-scanner"}:
        return {"vulnerable-dependency"}
    if tool_id == "trivy":
        tag_classes = {
            "vulnerability": "vulnerable-dependency",
            "secret": "secret",
            "misconfiguration": "misconfiguration",
        }
        classes = {
            tag_classes[tag.lower()]
            for tag in _string_tags(rule)
            if tag.lower() in tag_classes
        }
        if classes:
            return classes

    cwe_numbers = {
        int(match.group(1))
        for tag in _string_tags(result) + _string_tags(rule)
        for match in CWE_PATTERN.finditer(tag)
    }
    return {
        class_name
        for class_name, numbers in CLASS_CWES.items()
        if numbers.intersection(cwe_numbers)
    }


def _location(result: dict, set_root: str) -> tuple[str, int | None, int | None] | None:
    locations = _array(result.get("locations"))
    if not locations or not isinstance(locations[0], dict):
        return None
    physical = locations[0].get("physicalLocation")
    if not isinstance(physical, dict):
        return None
    artifact = physical.get("artifactLocation")
    uri = artifact.get("uri") if isinstance(artifact, dict) else None
    if not isinstance(uri, str) or not uri:
        return None

    path = unquote(uri)
    if path[:7].lower() == "file://":
        path = path[7:]
    path = path.removeprefix("./")

    components = path.split("/")
    root_positions = [index for index, part in enumerate(components) if part == set_root]
    if not root_positions:
        return None
    file_path = "/".join(components[root_positions[-1] :])

    region = physical.get("region")
    start = region.get("startLine") if isinstance(region, dict) else None
    if type(start) is not int or start < 1:
        return file_path, None, None
    end = region.get("endLine") if isinstance(region, dict) else None
    if type(end) is not int or end < start:
        end = start
    return file_path, start, end


def _package_token(value: str) -> str:
    return re.sub(r"[-_.]+", "-", value.strip("-_.").lower())


def _names_package(result: dict, package: object) -> bool:
    message = result.get("message")
    text = message.get("text") if isinstance(message, dict) else None
    if not isinstance(text, str) or not isinstance(package, str):
        return False
    expected = _package_token(package)
    if not expected:
        return False
    return any(
        _package_token(token.strip("-_.")) == expected
        for token in TOKEN_PATTERN.findall(text)
    )


def _matching_defects(
    result: dict,
    result_classes: set[str],
    path: str,
    start: int | None,
    end: int | None,
    defects: list[dict],
) -> set[int]:
    matched = set()
    for index, defect in enumerate(defects):
        if defect.get("file") != path or defect.get("class") not in result_classes:
            continue
        if defect.get("class") == "vulnerable-dependency":
            if _names_package(result, defect.get("package")):
                matched.add(index)
        elif (
            start is not None
            and end is not None
            and start <= defect.get("end_line", 0)
            and defect.get("start_line", 0) <= end
        ):
            matched.add(index)
    return matched


def confusion_matrix(labels: dict, sarif_documents: list[dict]) -> dict:
    defects = _array(labels.get("defects"))
    set_root: str = labels["set"]
    tool_findings: dict[
        str, list[tuple[dict, str, int | None, int | None, str | None, set[str]]]
    ] = {}

    for document in sarif_documents:
        runs = _array(document.get("runs")) if isinstance(document, dict) else []
        for run in runs:
            if not isinstance(run, dict):
                continue
            tool_id = _tool_id(run)
            findings = tool_findings.setdefault(tool_id, [])
            tool = run.get("tool")
            driver = tool.get("driver") if isinstance(tool, dict) else None
            rules = _array(driver.get("rules")) if isinstance(driver, dict) else []

            for result in _array(run.get("results")):
                if not isinstance(result, dict):
                    continue
                kind = result.get("kind")
                if kind is not None and kind != "fail":
                    continue
                if result.get("suppressions"):
                    continue
                location = _location(result, set_root)
                if location is None:
                    continue
                path, start, end = location
                rule_id = result.get("ruleId")
                if not isinstance(rule_id, str):
                    rule_id = None
                rule = _rule_for(result, rules)
                classes = _result_classes(result, rule, tool_id)
                findings.append((result, path, start, end, rule_id, classes))

    output_tools = {}
    for tool_id, findings in sorted(tool_findings.items()):
        found_defects: set[int] = set()
        false_positives = set()
        for result, path, start, end, rule_id, classes in findings:
            matches = _matching_defects(result, classes, path, start, end, defects)
            if matches:
                found_defects.update(matches)
            else:
                false_positives.add((rule_id, path, start, end))

        tp = len(found_defects)
        fp = len(false_positives)
        fn = len(defects) - tp
        precision = round(tp / (tp + fp), 4) if tp + fp else None
        recall = round(tp / len(defects), 4) if defects else None
        f1_denominator = 2 * tp + fp + fn
        f1 = round(2 * tp / f1_denominator, 4) if f1_denominator else None
        output_tools[tool_id] = {
            "tp": tp,
            "fp": fp,
            "fn": fn,
            "precision": precision,
            "recall": recall,
            "f1": f1,
        }

    return {"set": set_root, "defects": len(defects), "tools": output_tools}


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="per-tool confusion matrix of SARIF against labels (CI-SPEC.md P-23)"
    )
    parser.add_argument("--labels", required=True, help="the labels file (P-14)")
    parser.add_argument("sarif", nargs="+", help="SARIF 2.1.0 files")
    args = parser.parse_args(argv)
    with open(args.labels, encoding="utf-8") as fh:
        labels = json.load(fh)
    documents = []
    for path in args.sarif:
        with open(path, encoding="utf-8") as fh:
            documents.append(json.load(fh))
    json.dump(confusion_matrix(labels, documents), sys.stdout, indent=2)
    sys.stdout.write("\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
