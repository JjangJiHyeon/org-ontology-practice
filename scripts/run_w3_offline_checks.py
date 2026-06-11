import os
import json

def load_json(path):
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)

def run_offline_checks():
    nodes_path = os.path.join("data", "w3-nodes.json")
    rels_path = os.path.join("data", "w3-relationships.json")
    expected_path = os.path.join("harness", "w3-expected-results.json")

    if not os.path.exists(nodes_path) or not os.path.exists(rels_path):
        print("[FAIL] W3 nodes or relationships JSON files do not exist. Please run export_w3_lpg.py first.")
        return False

    nodes_list = load_json(nodes_path)
    rels = load_json(rels_path)
    expected_data = load_json(expected_path)

    nodes = {n["id"]: n for n in nodes_list}

    def has_label(node_id, label):
        return node_id in nodes and label in nodes[node_id]["labels"]

    def get_node_label(node_id):
        if node_id in nodes:
            return nodes[node_id]["properties"].get("label", "")
        return ""

    actual_results = {}

    # CQ1: 유지현은 어느 조직에 속해 있는가?
    cq1_res = []
    for r in rels:
        if r["from"] == "YooJiHyeon" and r["type"] == "MEMBER_OF":
            o_id = r["to"]
            if has_label(o_id, "OrganizationUnit"):
                cq1_res.append({
                    "person_id": "YooJiHyeon",
                    "person_label": get_node_label("YooJiHyeon"),
                    "organization_id": o_id,
                    "organization_label": get_node_label(o_id)
                })
    actual_results["CQ1"] = cq1_res

    # CQ2: 온톨로지본부의 책임자는 누구인가?
    cq2_res = []
    for r in rels:
        if r["from"] == "OntologyHQ" and r["type"] == "HAS_LEADER":
            p_id = r["to"]
            if has_label(p_id, "Person"):
                cq2_res.append({
                    "organization_id": "OntologyHQ",
                    "organization_label": get_node_label("OntologyHQ"),
                    "person_id": p_id,
                    "person_label": get_node_label(p_id)
                })
    actual_results["CQ2"] = cq2_res

    # CQ3: 차상민은 어떤 조직을 이끄는가?
    cq3_res = []
    for r in rels:
        if r["from"] == "ChaSangMin" and r["type"] == "LEADS":
            o_id = r["to"]
            if has_label(o_id, "OrganizationUnit"):
                cq3_res.append({
                    "person_id": "ChaSangMin",
                    "person_label": get_node_label("ChaSangMin"),
                    "organization_id": o_id,
                    "organization_label": get_node_label(o_id)
                })
    actual_results["CQ3"] = cq3_res

    # CQ4: 상무 직급자는 누구인가?
    cq4_res = []
    for r in rels:
        if r["type"] == "HAS_POSITION" and r["to"] == "ManagingDirector":
            p_id = r["from"]
            if has_label(p_id, "Person"):
                cq4_res.append({
                    "person_id": p_id,
                    "person_label": get_node_label(p_id),
                    "position_id": "ManagingDirector",
                    "position_label": get_node_label("ManagingDirector")
                })
    actual_results["CQ4"] = cq4_res

    # CQ5: AI CoE본부 산하에는 어떤 조직이 있는가?
    cq5_res = []
    for r in rels:
        if r["from"] == "AICoEHQ" and r["type"] == "HAS_SUB_UNIT":
            o_id = r["to"]
            # We match directly using HAS_SUB_UNIT (which can be inferred or explicit, here we match all direct sub-units)
            # Since AI CoE본부 (AICoEHQ) has direct sub-units AICoE and AILab, we check has_label and inferred.
            # In rdflib graph: AICoEHQ hasSubUnit AICoE, AICoEHQ hasSubUnit AILab.
            # To get direct sub-units (depth 1), we should filter by inferred: false.
            # (If transitively inferred, AICoEHQ might have other sub-units, but AICoEHQ only has two direct sub-units).
            # Let's filter by inferred = false to be safe and accurate, or just get all direct HAS_SUB_UNIT with inferred: false
            # W1/W2 CQ5 matches AICoE and AILab which are direct sub-units of AICoEHQ.
            if has_label(o_id, "OrganizationUnit") and not r.get("properties", {}).get("inferred", False):
                cq5_res.append({
                    "organization_id": o_id,
                    "organization_label": get_node_label(o_id)
                })
    actual_results["CQ5"] = cq5_res

    # CQ6: AX1본부의 구성원은 누구인가?
    cq6_res = []
    for r in rels:
        if r["from"] == "AX1HQ" and r["type"] == "HAS_MEMBER":
            p_id = r["to"]
            if has_label(p_id, "Person"):
                cq6_res.append({
                    "person_id": p_id,
                    "person_label": get_node_label(p_id)
                })
    actual_results["CQ6"] = cq6_res

    # CQ7: 조직별 표시 인원 수는 몇 명인가?
    cq7_res = []
    for n in nodes.values():
        if "OrganizationUnit" in n["labels"]:
            hc = n["properties"].get("reportedHeadcount")
            if hc is not None:
                cq7_res.append({
                    "organization_id": n["id"],
                    "organization_label": n["properties"].get("label", ""),
                    "reportedHeadcount": hc
                })
    actual_results["CQ7"] = cq7_res

    # CQ8: 유지현이 속한 조직의 상위 조직 경로는 무엇인가?
    # MUST follow explicit (inferred = false) SUB_UNIT_OF relations to calculate hop count/depth correctly
    cq8_res = []
    org_ids = [r["to"] for r in rels if r["from"] == "YooJiHyeon" and r["type"] == "MEMBER_OF" and has_label(r["to"], "OrganizationUnit")]
    
    visited = {}  # node_id -> depth
    queue = []
    for o_id in org_ids:
        # Initial step
        for r in rels:
            if r["from"] == o_id and r["type"] == "SUB_UNIT_OF" and not r.get("properties", {}).get("inferred", False):
                parent = r["to"]
                if has_label(parent, "OrganizationUnit") and parent not in visited:
                    visited[parent] = 1
                    queue.append((parent, 1))
                    
    while queue:
        curr, depth = queue.pop(0)
        for r in rels:
            if r["from"] == curr and r["type"] == "SUB_UNIT_OF" and not r.get("properties", {}).get("inferred", False):
                parent = r["to"]
                if has_label(parent, "OrganizationUnit") and parent not in visited:
                    visited[parent] = depth + 1
                    queue.append((parent, depth + 1))
                    
    for parent_id, depth in visited.items():
        cq8_res.append({
            "organization_id": parent_id,
            "organization_label": get_node_label(parent_id),
            "depth": depth
        })
    actual_results["CQ8"] = cq8_res

    # Validation
    all_passed = True
    print("\n=== W3 Offline LPG Competency Question Verification ===")
    
    for cq_item in expected_data["cqs"]:
        cq_id = cq_item["cq_id"].upper()
        question = cq_item["question"]
        expected = cq_item["expected"]
        actual = actual_results.get(cq_id, [])

        def normalize_item(item):
            norm = {}
            for k, v in item.items():
                if isinstance(v, str):
                    norm[k] = v.strip()
                else:
                    norm[k] = v
            return frozenset(norm.items())

        expected_set = {normalize_item(i) for i in expected}
        actual_set = {normalize_item(i) for i in actual}

        print(f"\nEvaluating {cq_id}: '{question}'")
        print(f"  Expected: {expected}")
        print(f"  Actual:   {actual}")

        if expected_set == actual_set:
            print(f"  [PASS] {cq_id} passed.")
        else:
            print(f"  [FAIL] {cq_id} failed!")
            all_passed = False

    print("\n" + "="*50)
    if all_passed:
        print("W3 offline LPG checks PASSED")
        return True
    else:
        print("W3 offline LPG checks FAILED")
        return False

if __name__ == "__main__":
    run_offline_checks()
