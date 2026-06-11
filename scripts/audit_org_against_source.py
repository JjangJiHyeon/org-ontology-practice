import os
import json
import glob
import sys

# Add scripts directory to sys.path so we can import reasoning_utils properly
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from rdflib import Graph, RDF, RDFS, Namespace, URIRef
from reasoning_utils import materialize_reasoning, PINS

def get_local_name(uri):
    if uri.fragment:
        return uri.fragment
    return str(uri).split("#")[-1].split("/")[-1]

def run_audit():
    # Load Source of Truth
    sot_path = os.path.join("harness", "org-source-of-truth.json")
    if not os.path.exists(sot_path):
        print(f"[FAIL] Source of Truth file not found at {sot_path}")
        return False
        
    with open(sot_path, "r", encoding="utf-8") as f:
        sot = json.load(f)
        
    print(f"[INFO] Loaded Source of Truth: {len(sot['organizations'])} organizations, {len(sot['people'])} people.")

    # 1. Load TTL and materialize reasoning
    ttl_path = os.path.join("ontology", "org-2026.ttl")
    if not os.path.exists(ttl_path):
        print(f"[FAIL] Ontology file not found at {ttl_path}")
        return False
        
    g = Graph()
    g.parse(ttl_path, format="turtle")
    inf_g = materialize_reasoning(g)
    
    # Helper to check triple existence in inferred graph
    def has_triple(s_id, p_uri, o_id):
        s = URIRef(f"http://example.org/pins#{s_id}")
        o = URIRef(f"http://example.org/pins#{o_id}")
        return (s, p_uri, o) in inf_g

    # Helper to get literal properties in inf_g
    def get_rdf_label(node_id):
        uri = URIRef(f"http://example.org/pins#{node_id}")
        # ko label
        ko_labels = [str(x) for x in inf_g.objects(uri, RDFS.label) if getattr(x, 'language', None) == 'ko']
        if ko_labels:
            return ko_labels[0].strip()
        # displayName
        display_names = list(inf_g.objects(uri, PINS.displayName))
        if display_names:
            return str(display_names[0]).strip()
        # default label
        all_labels = list(inf_g.objects(uri, RDFS.label))
        if all_labels:
            return str(all_labels[0]).strip()
        return None

    # Load W3 LPG JSON files
    nodes_path = os.path.join("data", "w3-nodes.json")
    rels_path = os.path.join("data", "w3-relationships.json")
    lpg_nodes = {}
    lpg_rels = []
    
    if os.path.exists(nodes_path) and os.path.exists(rels_path):
        with open(nodes_path, "r", encoding="utf-8") as f:
            lpg_nodes_list = json.load(f)
            lpg_nodes = {n["id"]: n for n in lpg_nodes_list}
        with open(rels_path, "r", encoding="utf-8") as f:
            lpg_rels = json.load(f)
        print("[INFO] Loaded W3 LPG JSON files for comparison.")
    else:
        print("[WARNING] W3 LPG JSON files not found. LPG JSON validation will fail.")

    all_passed = True

    # ----------------------------------------------------
    # A. TTL & LPG Organization Validation
    # ----------------------------------------------------
    print("\n--- A. Organization Validation ---")
    for org in sot["organizations"]:
        org_id = org["id"]
        expected_label = org["label"].strip()
        expected_hc = org["reportedHeadcount"]
        
        # 1. Check existence in TTL
        org_uri = URIRef(f"http://example.org/pins#{org_id}")
        if (org_uri, None, None) not in inf_g:
            print(f"[FAIL] Organization '{org_id}' does not exist in TTL.")
            all_passed = False
            continue
        print(f"[PASS] Organization exists: {org_id}")
        
        # 2. Check label in TTL
        actual_label = get_rdf_label(org_id)
        if actual_label != expected_label:
            print(f"[FAIL] Label mismatch for {org_id} in TTL: Expected '{expected_label}', Actual '{actual_label}'")
            all_passed = False
        else:
            print(f"[PASS] Organization label matched: {org_id} -> {expected_label}")
            
        # 3. Check reportedHeadcount in TTL
        hc_val = inf_g.value(org_uri, PINS.reportedHeadcount)
        if hc_val is None:
            print(f"[FAIL] reportedHeadcount not found for {org_id} in TTL.")
            all_passed = False
        elif int(hc_val) != expected_hc:
            print(f"[FAIL] reportedHeadcount mismatch for {org_id} in TTL: Expected {expected_hc}, Actual {int(hc_val)}")
            all_passed = False
        else:
            print(f"[PASS] reportedHeadcount matched: {org_id} -> {expected_hc}")
            
        # 4. Check parent (subUnitOf) relation in TTL
        if org["parent"]:
            if not has_triple(org_id, PINS.subUnitOf, org["parent"]):
                print(f"[FAIL] Relation missing in TTL: {org_id} subUnitOf {org['parent']}")
                all_passed = False
            else:
                print(f"[PASS] subUnitOf matched: {org_id} -> {org['parent']}")
                
        # 5. Check leader (hasLeader) relation in TTL
        if org["leader"]:
            if not has_triple(org_id, PINS.hasLeader, org["leader"]):
                print(f"[FAIL] Relation missing in TTL: {org_id} hasLeader {org['leader']}")
                all_passed = False
            else:
                print(f"[PASS] hasLeader matched: {org_id} -> {org['leader']}")

        # 6. Check LPG JSON Node
        if lpg_nodes:
            if org_id not in lpg_nodes:
                print(f"[FAIL] Organization '{org_id}' missing in LPG nodes JSON.")
                all_passed = False
            else:
                lpg_org = lpg_nodes[org_id]
                # Check labels
                if "OrganizationUnit" not in lpg_org["labels"] or org["type"] not in lpg_org["labels"]:
                    print(f"[FAIL] Organization '{org_id}' labels mismatch in LPG nodes JSON: {lpg_org['labels']}")
                    all_passed = False
                # Check property label
                if lpg_org["properties"].get("label", "").strip() != expected_label:
                    print(f"[FAIL] Organization '{org_id}' label mismatch in LPG nodes JSON: Expected '{expected_label}', Actual '{lpg_org['properties'].get('label')}'")
                    all_passed = False
                # Check headcount
                if lpg_org["properties"].get("reportedHeadcount") != expected_hc:
                    print(f"[FAIL] Organization '{org_id}' headcount mismatch in LPG: Expected {expected_hc}, Actual {lpg_org['properties'].get('reportedHeadcount')}")
                    all_passed = False
                print(f"[PASS] LPG nodes JSON matched: {org_id}")

    # ----------------------------------------------------
    # B. TTL & LPG Person Validation
    # ----------------------------------------------------
    print("\n--- B. Person Validation ---")
    for person in sot["people"]:
        p_id = person["id"]
        expected_label = person["label"].strip()
        expected_pos = person["position"]
        expected_member = person["memberOf"]
        expected_leads = person["leads"]
        
        # 1. Check existence in TTL
        p_uri = URIRef(f"http://example.org/pins#{p_id}")
        if (p_uri, None, None) not in inf_g:
            print(f"[FAIL] Person '{p_id}' does not exist in TTL.")
            all_passed = False
            continue
        print(f"[PASS] Person exists: {p_id}")
        
        # 2. Check label in TTL
        actual_label = get_rdf_label(p_id)
        if actual_label != expected_label:
            print(f"[FAIL] Label mismatch for {p_id} in TTL: Expected '{expected_label}', Actual '{actual_label}'")
            all_passed = False
        else:
            print(f"[PASS] Person label matched: {p_id} -> {expected_label}")
            
        # 3. Check position in TTL
        if not has_triple(p_id, PINS.hasPosition, expected_pos):
            print(f"[FAIL] Relation missing in TTL: {p_id} hasPosition {expected_pos}")
            all_passed = False
        else:
            print(f"[PASS] hasPosition matched: {p_id} -> {expected_pos}")
            
        # 4. Check memberOf in TTL
        if not has_triple(p_id, PINS.memberOf, expected_member):
            print(f"[FAIL] Relation missing in TTL: {p_id} memberOf {expected_member}")
            all_passed = False
        else:
            print(f"[PASS] memberOf matched: {p_id} -> {expected_member}")
            
        # 5. Check leads in TTL
        if expected_leads:
            if not has_triple(p_id, PINS.leads, expected_leads):
                print(f"[FAIL] Relation missing in TTL: {p_id} leads {expected_leads}")
                all_passed = False
            else:
                print(f"[PASS] leads matched: {p_id} -> {expected_leads}")
                
        # 6. Check LPG JSON Node
        if lpg_nodes:
            if p_id not in lpg_nodes:
                print(f"[FAIL] Person '{p_id}' missing in LPG nodes JSON.")
                all_passed = False
            else:
                lpg_p = lpg_nodes[p_id]
                if "Person" not in lpg_p["labels"]:
                    print(f"[FAIL] Person '{p_id}' labels mismatch in LPG nodes JSON: {lpg_p['labels']}")
                    all_passed = False
                if lpg_p["properties"].get("label", "").strip() != expected_label:
                    print(f"[FAIL] Person '{p_id}' label mismatch in LPG nodes JSON: Expected '{expected_label}', Actual '{lpg_p['properties'].get('label')}'")
                    all_passed = False
                print(f"[PASS] LPG nodes JSON matched: {p_id}")

    # ----------------------------------------------------
    # C. W3 LPG Relationships Verification
    # ----------------------------------------------------
    print("\n--- C. LPG Relationships Validation ---")
    if lpg_rels:
        # Convert relations to set for faster check
        rel_set = {(r["from"], r["type"], r["to"]) for r in lpg_rels}
        
        # Verify SOT relations are in LPG relationships
        for person in sot["people"]:
            p_id = person["id"]
            
            # Position
            if (p_id, "HAS_POSITION", person["position"]) not in rel_set:
                print(f"[FAIL] Relationship missing in LPG JSON: {p_id} HAS_POSITION {person['position']}")
                all_passed = False
                
            # Member of
            if (p_id, "MEMBER_OF", person["memberOf"]) not in rel_set:
                print(f"[FAIL] Relationship missing in LPG JSON: {p_id} MEMBER_OF {person['memberOf']}")
                all_passed = False
                
            # Leads
            if person["leads"]:
                if (p_id, "LEADS", person["leads"]) not in rel_set:
                    print(f"[FAIL] Relationship missing in LPG JSON: {p_id} LEADS {person['leads']}")
                    all_passed = False
                    
        for org in sot["organizations"]:
            org_id = org["id"]
            
            # Parent (SUB_UNIT_OF)
            if org["parent"]:
                if (org_id, "SUB_UNIT_OF", org["parent"]) not in rel_set:
                    print(f"[FAIL] Relationship missing in LPG JSON: {org_id} SUB_UNIT_OF {org['parent']}")
                    all_passed = False
                    
            # Leader (HAS_LEADER)
            if org["leader"]:
                if (org_id, "HAS_LEADER", org["leader"]) not in rel_set:
                    print(f"[FAIL] Relationship missing in LPG JSON: {org_id} HAS_LEADER {org['leader']}")
                    all_passed = False
                    
        print("[INFO] LPG relationships verification completed.")

    # ----------------------------------------------------
    # D. OCR Typo Scan (required_absent_labels / required_correct_labels)
    # ----------------------------------------------------
    print("\n--- D. OCR Typo Scan ---")
    
    # 1. Define files to scan
    scan_patterns = [
        os.path.join("ontology", "org-2026.ttl"),
        os.path.join("ontology", "org-2026.owl"),
        os.path.join("data", "*.json"),
        os.path.join("neo4j", "w3_seed.cypher"),
        os.path.join("harness", "*expected-results*.json")
    ]
    
    scan_files = []
    for pattern in scan_patterns:
        scan_files.extend(glob.glob(pattern))
        
    print(f"[INFO] Scanning {len(scan_files)} files for typos and correct labels.")

    # Dictionary to collect search hits for report
    absent_hits = {label: [] for label in sot["required_absent_labels"]}
    correct_hits = {label: [] for label in sot["required_correct_labels"]}
    
    for file_path in scan_files:
        # Avoid checking the source of truth file itself
        if "org-source-of-truth.json" in file_path:
            continue
            
        try:
            with open(file_path, "r", encoding="utf-8") as sf:
                content = sf.read()
                
            # Scan absent labels (should NOT exist)
            for label in sot["required_absent_labels"]:
                if label in content:
                    absent_hits[label].append(file_path)
                    
            # Scan correct labels (should exist in the project)
            for label in sot["required_correct_labels"]:
                if label in content:
                    correct_hits[label].append(file_path)
        except Exception as e:
            print(f"[WARNING] Could not scan file {file_path}: {e}")

    # Report absent labels
    absent_clean = True
    for label, files in absent_hits.items():
        if files:
            print(f"[FAIL] Typo found: '{label}' in {files}")
            absent_clean = False
            all_passed = False
        else:
            print(f"[PASS] Absent typo verified: '{label}' is clean.")
            
    # Report correct labels
    correct_clean = True
    for label, files in correct_hits.items():
        if not files:
            print(f"[FAIL] Required correct label missing in scan: '{label}'")
            correct_clean = False
            all_passed = False
        else:
            print(f"[PASS] Correct label verified: '{label}' exists in {len(files)} files.")

    # ----------------------------------------------------
    # E. Final Conclusion
    # ----------------------------------------------------
    print("\n" + "="*50)
    if all_passed:
        print("ORG SOURCE AUDIT PASSED")
        return True
    else:
        print("ORG SOURCE AUDIT FAILED")
        return False

if __name__ == "__main__":
    success = run_audit()
    if not success:
        sys.exit(1)
    else:
        sys.exit(0)
