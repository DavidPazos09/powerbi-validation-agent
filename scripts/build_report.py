#!/usr/bin/env python
"""Skill 4 - validation-report.

Builds the PBIR report of the validation tool on top of an OFFICIAL scaffold (``powerbi-report-author scaffold``),
then writes pages/visuals from the declarative layout in templates/validation-report/layout.json.
The visual JSON follows the structures observed in the reference report (see docs/architecture.md):

  * slicer over the field-parameter display column, strictSingleSelect, preselected through objects.general.filter
  * cardVisual / tableEx whose queryState carries ``fieldParameters`` (index/length) and a real initial projection
  * measure-driven tables (formula DAX, metric name)

Output: <out>/<base>.pbip + <base>.Report/ (the SemanticModel written by validation-model sits next to it) and
report-manifest.json with every semantic reference used (table/column/measure) for the tester.
"""
from __future__ import annotations

import argparse
import json
import os
import sys
from typing import Any, Dict, List, Optional, Tuple

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from pbv import __version__, common  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
LAYOUT = os.path.join(HERE, "..", "templates", "validation-report", "layout.json")
VC_SCHEMA = "https://developer.microsoft.com/json-schemas/fabric/item/report/definition/visualContainer/{v}/schema.json"


def lit(v: str) -> Dict[str, Any]:
    return {"expr": {"Literal": {"Value": v}}}


def q(s: str) -> str:
    """PBIR string literal"""
    return "'" + s.replace("'", "''") + "'"


def col_field(entity: str, prop: str) -> Dict[str, Any]:
    return {"Column": {"Expression": {"SourceRef": {"Entity": entity}}, "Property": prop}}


def meas_field(entity: str, prop: str) -> Dict[str, Any]:
    return {"Measure": {"Expression": {"SourceRef": {"Entity": entity}}, "Property": prop}}


def proj(field: Dict[str, Any], kind: str, entity: str, prop: str, bracket_name: bool = True, active: Optional[bool] = None) -> Dict[str, Any]:
    native = f"{entity}[{prop}]" if (bracket_name and kind == "col") else prop
    p = {"field": field, "queryRef": f"{entity}.{prop}", "nativeQueryRef": native}
    if active is not None:
        p["active"] = active
    return p


def title_obj(text: str) -> Dict[str, Any]:
    return {"title": [{"properties": {"show": lit("true"), "text": lit(q(text))}}]}


def base_visual(name: str, pos: Dict[str, Any], z: int, schema_v: str) -> Dict[str, Any]:
    return {"$schema": VC_SCHEMA.format(v=schema_v), "name": name,
            "position": {"x": pos["x"], "y": pos["y"], "z": z, "height": pos["h"], "width": pos["w"], "tabOrder": z}}


def slicer_filter(entity: str, hidden_col: str, display_col: str, nameof_value: str, label: str) -> Dict[str, Any]:
    return {"filter": {"Version": 2, "From": [{"Name": "m", "Entity": entity, "Type": 0}], "Where": [{
        "Condition": {"In": {"Expressions": [{"Column": {"Expression": {"SourceRef": {"Source": "m"}}, "Property": hidden_col}}],
                             "Values": [[{"Literal": {"Value": q(nameof_value)}}]]}},
        "Annotations": {"filterExpressionMetadata": {
            "expressions": [col_field(entity, display_col)],
            "decomposedIdentities": {"values": [[{"0": [{"Literal": {"Value": q(nameof_value)}}]}]],
                                     "columns": [{"value": col_field(entity, hidden_col)}]},
            "valueMap": [{"0": label}]}}}]}}


def build_slicer(name, pos, z, sv, entity, display_col, hidden_col, nameof_value, label, single, title) -> Dict[str, Any]:
    v = base_visual(name, pos, z, sv)
    v["visual"] = {
        "visualType": "slicer",
        "query": {"queryState": {"Values": {"projections": [
            {"field": col_field(entity, display_col), "queryRef": f"{entity}.{display_col}", "nativeQueryRef": display_col, "active": True}]}}},
        "objects": {
            "general": [{"properties": {"orientation": lit("0D"),
                                        "filter": slicer_filter(entity, hidden_col, display_col, nameof_value, label),
                                        "selfFilterEnabled": lit("true")}}],
            "selection": [{"properties": {"selectAllCheckboxEnabled": lit("false" if single else "true"),
                                          "strictSingleSelect": lit("true" if single else "false")}}],
            "header": [{"properties": {"textSize": lit("10D")}}],
            "items": [{"properties": {"textSize": lit("10D")}}]},
        "visualContainerObjects": title_obj(title),
        "drillFilterOtherVisuals": True}
    return v


def build_card(name, pos, z, sv, field, entity, prop, params, title) -> Dict[str, Any]:
    v = base_visual(name, pos, z, sv)
    state = {"Data": {"projections": [proj(field, "meas", entity, prop)]}}
    if params:
        state["Data"]["fieldParameters"] = params
    v["visual"] = {"visualType": "cardVisual", "query": {"queryState": state, "sortDefinition": {"isDefaultSort": True}},
                   "objects": {"label": [{"properties": {"show": lit("false")}, "selector": {"id": "default"}}],
                               "value": [{"properties": {"fontSize": lit("20D"), "bold": lit("true"),
                                                         "horizontalAlignment": lit("'center'")}, "selector": {"id": "default"}}]},
                   "visualContainerObjects": title_obj(title), "drillFilterOtherVisuals": True}
    return v


def build_table(name, pos, z, sv, projections, params, title) -> Dict[str, Any]:
    v = base_visual(name, pos, z, sv)
    state = {"Values": {"projections": projections}}
    if params:
        state["Values"]["fieldParameters"] = params
    v["visual"] = {"visualType": "tableEx", "query": {"queryState": state},
                   "objects": {"grid": [{"properties": {"rowPadding": lit("2D")}}]},
                   "visualContainerObjects": {**title_obj(title)}, "drillFilterOtherVisuals": True}
    return v


def build_textbox(name, pos, z, sv, text, size="12pt", bold=False) -> Dict[str, Any]:
    v = base_visual(name, pos, z, sv)
    run = {"value": text, "textStyle": {"fontSize": size, **({"fontWeight": "bold"} if bold else {})}}
    v["visual"] = {"visualType": "textbox",
                   "objects": {"general": [{"properties": {"paragraphs": [{"textRuns": [run], "horizontalTextAlignment": "left"}]}}]},
                   "drillFilterOtherVisuals": True}
    return v


def fparam(entity: str, prop: str, index: int, length: int) -> Dict[str, Any]:
    return {"parameterExpr": col_field(entity, prop), "index": index, "length": length}


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--catalog", required=True)
    ap.add_argument("--model-manifest", required=True, help="validation-model-manifest.json written by skill 3")
    ap.add_argument("--layout", default=LAYOUT)
    ap.add_argument("--initial-metric", help="name of the metric selected when the report opens")
    args = ap.parse_args()

    cat = common.read_json(args.catalog)
    vm = common.read_json(args.model_manifest)
    layout = common.read_json(args.layout)
    root = vm["project"]["root"]
    base = vm["project"]["baseName"]
    names = cat["config"]["tableNames"]
    SEL, MF, FM, HOST = names["selector"], names["metricFields"], names["modelFields"], names["host"]
    sv = layout["visualContainerSchemaVersion"]

    # --- initial state -------------------------------------------------------------------------------------
    items = cat["selector"]["items"]
    if not items:
        raise SystemExit("catalog has no selectable measures")
    by_name = {m["name"]: m for m in cat["measures"]}
    pick = None
    if args.initial_metric:
        pick = next((i for i in items if i["label"] == args.initial_metric), None)
        if not pick:
            raise SystemExit(f"initial metric '{args.initial_metric}' is not selectable")
    if not pick:
        pick = next((i for i in items if by_name[i["label"]]["dependencies"]["columns"]
                     and by_name[i["label"]]["rowInspection"]["level"] == "direct"), items[0])
    init = by_name[pick["label"]]
    init_fields = [(c["table"], c["column"]) for c in init["dependencies"]["columns"]]
    first_model = cat["modelFields"]["rows"][0] if cat["modelFields"]["rows"] else None

    # --- scaffold (official) ------------------------------------------------------------------------------
    exe = common.find_npm_cli("powerbi-report-author")
    if not exe:
        raise SystemExit("powerbi-report-author CLI not found (npm i -g @microsoft/powerbi-report-authoring-cli)")
    r = common.run_cli([exe, "scaffold", root, "--name", base, "--model-path", f"../{base}.SemanticModel",
                        "--page-name", layout["pages"][0]["displayName"], "--offline", "--force"])
    if r["code"] != 0:
        raise SystemExit(f"scaffold failed: {r['stderr'][:300] or r['stdout'][:300]}")
    sc = json.loads(r["stdout"])["data"]
    rep = os.path.join(root, f"{base}.Report", "definition")
    pages_dir = os.path.join(rep, "pages")
    # remove scaffold's blank page; rewrite pages from layout
    import shutil
    shutil.rmtree(os.path.join(pages_dir, sc["pageId"]))
    refs: List[Dict[str, str]] = []

    def ref(kind: str, entity: str, prop: str, where: str) -> None:
        refs.append({"kind": kind, "entity": entity, "property": prop, "where": where})

    page_ids: List[str] = []
    for pg in layout["pages"]:
        pid = common.stable_hex(20, "page", base, pg["id"])
        page_ids.append(pid)
        pdir = os.path.join(pages_dir, pid)
        common.write_json(os.path.join(pdir, "page.json"), {
            "$schema": "https://developer.microsoft.com/json-schemas/fabric/item/report/definition/page/2.1.0/schema.json",
            "name": pid, "displayName": pg["displayName"], "displayOption": "FitToPage", "height": 720, "width": 1280})
        z = 1000
        for spec in pg["visuals"]:
            z += 1000
            vid = common.stable_hex(20, "visual", base, pg["id"], spec["id"])
            pos = spec["pos"]
            t = spec["type"]
            if t == "textbox":
                v = build_textbox(vid, pos, z, sv, spec["text"], spec.get("size", "12pt"), spec.get("bold", False))
            elif t == "metricSlicer":
                v = build_slicer(vid, pos, z, sv, SEL, SEL, f"{SEL} Campos", pick["nameof"], pick["label"], True, spec["title"])
                ref("column", SEL, SEL, f"{pg['id']}/{spec['id']}"); ref("column", SEL, f"{SEL} Campos", f"{pg['id']}/{spec['id']}")
            elif t == "fieldSlicer":
                if not first_model:
                    continue
                nameof = f"'{first_model['table']}'[{first_model['column']}]"
                v = build_slicer(vid, pos, z, sv, FM, "Campo", "Nombre Campo", nameof, first_model["label"], False, spec["title"])
                ref("column", FM, "Campo", f"{pg['id']}/{spec['id']}"); ref("column", FM, "Nombre Campo", f"{pg['id']}/{spec['id']}")
            elif t == "metricValueCard":
                v = build_card(vid, pos, z, sv, meas_field(init["table"], init["name"]), init["table"], init["name"],
                               [fparam(SEL, SEL, 0, 1)], spec["title"])
                ref("measure", init["table"], init["name"], f"{pg['id']}/{spec['id']}"); ref("column", SEL, SEL, f"{pg['id']}/{spec['id']}")
            elif t == "metricNameCard":
                v = build_card(vid, pos, z, sv, meas_field(HOST, "Nombre Métrica Seleccionada"), HOST, "Nombre Métrica Seleccionada", None, spec["title"])
                ref("measure", HOST, "Nombre Métrica Seleccionada", f"{pg['id']}/{spec['id']}")
            elif t == "daxTable":
                v = build_table(vid, pos, z, sv, [proj(meas_field(HOST, "DAX Métrica Seleccionada"), "meas", HOST, "DAX Métrica Seleccionada")], None, spec["title"])
                ref("measure", HOST, "DAX Métrica Seleccionada", f"{pg['id']}/{spec['id']}")
            elif t == "metricFieldsTable":
                ps = [proj(col_field(a, b), "col", a, b) for a, b in init_fields]
                ps.append(proj(meas_field(init["table"], init["name"]), "meas", init["table"], init["name"]))
                v = build_table(vid, pos, z, sv, ps, [fparam(MF, "Campo", 0, len(init_fields)), fparam(SEL, SEL, len(init_fields), 1)], spec["title"])
                for a, b in init_fields:
                    ref("column", a, b, f"{pg['id']}/{spec['id']}")
                ref("measure", init["table"], init["name"], f"{pg['id']}/{spec['id']}")
                ref("column", MF, "Campo", f"{pg['id']}/{spec['id']}"); ref("column", SEL, SEL, f"{pg['id']}/{spec['id']}")
            elif t == "rowsTable":
                if not first_model:
                    continue
                v = build_table(vid, pos, z, sv, [proj(col_field(first_model["table"], first_model["column"]), "col", first_model["table"], first_model["column"])],
                                [fparam(FM, "Campo", 0, 1)], spec["title"])
                ref("column", first_model["table"], first_model["column"], f"{pg['id']}/{spec['id']}"); ref("column", FM, "Campo", f"{pg['id']}/{spec['id']}")
            else:
                raise SystemExit(f"unknown visual type in layout: {t}")
            common.write_json(os.path.join(pdir, "visuals", vid, "visual.json"), v)

    common.write_json(os.path.join(pages_dir, "pages.json"), {
        "$schema": "https://developer.microsoft.com/json-schemas/fabric/item/report/definition/pagesMetadata/1.1.0/schema.json",
        "pageOrder": page_ids, "activePageName": page_ids[0]})
    # deterministic logicalId for idempotent re-runs
    plat = os.path.join(root, f"{base}.Report", ".platform")
    pj = common.read_json(plat)
    pj["config"]["logicalId"] = common.stable_uuid("logical", "report", base)
    common.write_json(plat, pj)

    uniq = {(r["kind"], r["entity"], r["property"]) for r in refs}
    out = {
        "schemaVersion": "1.0",
        "tool": {"name": "powerbi-validation-agent", "version": __version__, "skill": "validation-report"},
        "generatedAt": common.utc_now(),
        "template": {"name": layout["name"], "version": layout["version"], "visualContainerSchema": sv},
        "scaffold": {"cli": "powerbi-report-author scaffold --offline", "reportSchema": "as pinned by the installed CLI"},
        "project": {"pbip": os.path.join(root, f"{base}.pbip"), "reportDir": os.path.join(root, f"{base}.Report")},
        "pages": [{"id": pid, "displayName": pg["displayName"], "visuals": len(pg["visuals"])} for pid, pg in zip(page_ids, layout["pages"])],
        "initialState": {"metric": init["name"], "metricId": init["id"], "fields": [f"{a}[{b}]" for a, b in init_fields],
                         "firstModelField": first_model["label"] if first_model else None},
        "semanticReferences": [{"kind": k, "entity": e, "property": p} for k, e, p in sorted(uniq)],
        "evidence": {"jsonStructure": "derived from reference report + validated with powerbi-report-author validate (see validation-report.md)",
                     "rendering": "NOT verified by this skill; the tester reports whether Desktop rendering was checked"},
    }
    common.write_json(os.path.join(root, "report-manifest.json"), out)
    print(json.dumps({"pbip": out["project"]["pbip"], "pages": len(page_ids), "references": len(uniq), "initialMetric": init["name"]}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
