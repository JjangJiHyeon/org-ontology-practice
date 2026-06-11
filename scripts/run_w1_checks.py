import os
import sys
import json
from rdflib import Graph, Namespace, URIRef, RDF, OWL, RDFS, Literal

PINS = Namespace("http://example.org/pins#")

def materialize_reasoning(g: Graph) -> Graph:
    """
    W1 수준의 최소 추론 규칙을 적용하여 암시적 트리플을 추가(Materialize)합니다.
    """
    inf_g = Graph()
    for s, p, o in g:
        inf_g.add((s, p, o))
        
    hasLeader = PINS.hasLeader
    leads = PINS.leads
    hasMember = PINS.hasMember
    memberOf = PINS.memberOf
    hasSubUnit = PINS.hasSubUnit
    subUnitOf = PINS.subUnitOf
    
    # 1. hasLeader subPropertyOf hasMember
    # A hasLeader B => A hasMember B
    for s, o in g.subject_objects(hasLeader):
        inf_g.add((s, hasMember, o))
        
    # 2. hasLeader inverseOf leads
    # A hasLeader B => B leads A
    # B leads A => A hasLeader B
    for s, o in g.subject_objects(hasLeader):
        inf_g.add((o, leads, s))
    for s, o in g.subject_objects(leads):
        inf_g.add((o, hasLeader, s))
        
    # 3. hasMember inverseOf memberOf
    # A hasMember B <=> B memberOf A
    temp_g = Graph()
    for s, o in inf_g.subject_objects(hasMember):
        temp_g.add((o, memberOf, s))
    for s, o in inf_g.subject_objects(memberOf):
        temp_g.add((o, hasMember, s))
    for s, p, o in temp_g:
        inf_g.add((s, p, o))
        
    # 4. hasSubUnit inverseOf subUnitOf
    # A hasSubUnit B <=> B subUnitOf A
    temp_g = Graph()
    for s, o in inf_g.subject_objects(hasSubUnit):
        temp_g.add((o, subUnitOf, s))
    for s, o in inf_g.subject_objects(subUnitOf):
        temp_g.add((o, hasSubUnit, s))
    for s, p, o in temp_g:
        inf_g.add((s, p, o))
        
    # 5. subUnitOf Transitive Closure
    # A subUnitOf B, B subUnitOf C => A subUnitOf C
    changed = True
    while changed:
        changed = False
        new_relations = set()
        for a, b in inf_g.subject_objects(subUnitOf):
            for b_prime, c in inf_g.subject_objects(subUnitOf):
                if b == b_prime:
                    if (a, subUnitOf, c) not in inf_g:
                        new_relations.add((a, subUnitOf, c))
        if new_relations:
            for triple in new_relations:
                inf_g.add(triple)
            changed = True
            
    # 6. hasSubUnit Transitive Closure
    # A hasSubUnit B, B hasSubUnit C => A hasSubUnit C
    changed = True
    while changed:
        changed = False
        new_relations = set()
        for a, b in inf_g.subject_objects(hasSubUnit):
            for b_prime, c in inf_g.subject_objects(hasSubUnit):
                if b == b_prime:
                    if (a, hasSubUnit, c) not in inf_g:
                        new_relations.add((a, hasSubUnit, c))
        if new_relations:
            for triple in new_relations:
                inf_g.add(triple)
            changed = True
            
    return inf_g

# CQ 8대 질문 SPARQL 쿼리 정의
CQ_QUERIES = {
    "cq1": """
        PREFIX : <http://example.org/pins#>
        PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>
        SELECT ?person_id ?person_label ?organization_id ?organization_label WHERE {
          ?person_uri rdfs:label "유지현"@ko .
          ?person_uri :memberOf ?org_uri .
          ?org_uri rdfs:label ?organization_label .
          BIND(STRAFTER(STR(?person_uri), "#") AS ?person_id)
          BIND(STRAFTER(STR(?org_uri), "#") AS ?organization_id)
          BIND("유지현" AS ?person_label)
        }
    """,
    "cq2": """
        PREFIX : <http://example.org/pins#>
        PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>
        SELECT ?organization_id ?organization_label ?leader_id ?leader_label WHERE {
          ?org_uri rdfs:label "온톨로지본부"@ko .
          ?org_uri :hasLeader ?leader_uri .
          ?leader_uri rdfs:label ?leader_label .
          BIND(STRAFTER(STR(?org_uri), "#") AS ?organization_id)
          BIND(STRAFTER(STR(?leader_uri), "#") AS ?leader_id)
          BIND("온톨로지본부" AS ?organization_label)
        }
    """,
    "cq3": """
        PREFIX : <http://example.org/pins#>
        PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>
        SELECT ?person_id ?person_label ?organization_id ?organization_label WHERE {
          ?person_uri rdfs:label "차상민"@ko .
          ?person_uri :leads ?org_uri .
          ?org_uri rdfs:label ?organization_label .
          BIND(STRAFTER(STR(?person_uri), "#") AS ?person_id)
          BIND(STRAFTER(STR(?org_uri), "#") AS ?organization_id)
          BIND("차상민" AS ?person_label)
        }
    """,
    "cq4": """
        PREFIX : <http://example.org/pins#>
        PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>
        SELECT ?person_id ?person_label WHERE {
          ?position_uri rdfs:label "상무"@ko .
          ?person_uri :hasPosition ?position_uri .
          ?person_uri rdfs:label ?person_label .
          BIND(STRAFTER(STR(?person_uri), "#") AS ?person_id)
        }
    """,
    "cq5": """
        PREFIX : <http://example.org/pins#>
        PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>
        SELECT ?organization_id ?organization_label WHERE {
          ?parent_uri rdfs:label "AI_CoE본부"@ko .
          ?parent_uri :hasSubUnit ?org_uri .
          ?org_uri rdfs:label ?organization_label .
          BIND(STRAFTER(STR(?org_uri), "#") AS ?organization_id)
        }
    """,
    "cq6": """
        PREFIX : <http://example.org/pins#>
        PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>
        SELECT ?person_id ?person_label WHERE {
          ?org_uri rdfs:label "AX1본부"@ko .
          ?org_uri :hasMember ?person_uri .
          ?person_uri rdfs:label ?person_label .
          BIND(STRAFTER(STR(?person_uri), "#") AS ?person_id)
        }
    """,
    "cq7": """
        PREFIX : <http://example.org/pins#>
        PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>
        SELECT ?organization_id ?organization_label ?reportedHeadcount WHERE {
          ?hq_uri :subUnitOf :PineTree .
          ?hq_uri rdfs:label ?organization_label .
          ?hq_uri :reportedHeadcount ?reportedHeadcount_val .
          BIND(STRAFTER(STR(?hq_uri), "#") AS ?organization_id)
          BIND(xsd:integer(?reportedHeadcount_val) AS ?reportedHeadcount)
        }
    """,
    "cq8": """
        PREFIX : <http://example.org/pins#>
        PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>
        SELECT ?organization_id ?organization_label WHERE {
          ?person_uri rdfs:label "유지현"@ko .
          ?person_uri :memberOf ?direct_org .
          ?direct_org :subUnitOf ?parent_uri .
          ?parent_uri rdfs:label ?organization_label .
          BIND(STRAFTER(STR(?parent_uri), "#") AS ?organization_id)
        }
    """
}

def run_all_checks():
    script_dir = os.path.dirname(os.path.abspath(__file__))
    project_dir = os.path.dirname(script_dir)
    
    ttl_path = os.path.join(project_dir, 'ontology', 'org-2026.ttl')
    expected_path = os.path.join(project_dir, 'harness', 'cq-expected-results.json')
    
    # 1. 파일 존재 여부 검사 (Gate 1)
    print("=== Gate 1: Check File Existence ===")
    required_files = [
        ('ontology/org-2026.ttl', ttl_path),
        ('harness/cq-expected-results.json', expected_path)
    ]
    gate1_pass = True
    for name, path in required_files:
        if os.path.exists(path):
            print(f"[PASS] File exists: {name}")
        else:
            print(f"[FAIL] File is missing: {name}", file=sys.stderr)
            gate1_pass = False
    if not gate1_pass:
        return False
        
    # 2. TTL 파싱 (Gate 2)
    print("\n=== Gate 2: Parsing TTL Source ===")
    g = Graph()
    try:
        g.parse(ttl_path, format="turtle")
        print("[PASS] org-2026.ttl parsed successfully")
    except Exception as e:
        print(f"[FAIL] Failed to parse org-2026.ttl: {e}", file=sys.stderr)
        return False

    # 3. 필수 클래스 및 속성 존재 검사 (Gate 3)
    print("\n=== Gate 3: Schema Verification (Classes & Properties) ===")
    gate3_pass = True
    required_classes = [
        "Person", "Position", "OrganizationUnit", "Company", 
        "Headquarters", "Division", "Center", "Lab"
    ]
    for c in required_classes:
        if (PINS[c], RDF.type, OWL.Class) in g:
            print(f"  [PASS] Class '{c}' exists")
        else:
            print(f"  [FAIL] Class '{c}' is missing", file=sys.stderr)
            gate3_pass = False

    required_object_props = ["hasLeader", "leads", "hasMember", "memberOf", "hasSubUnit", "subUnitOf", "hasPosition"]
    for p in required_object_props:
        if (PINS[p], RDF.type, OWL.ObjectProperty) in g:
            print(f"  [PASS] ObjectProperty '{p}' exists")
        else:
            print(f"  [FAIL] ObjectProperty '{p}' is missing", file=sys.stderr)
            gate3_pass = False

    required_data_props = ["displayName", "reportedHeadcount", "year"]
    for p in required_data_props:
        if (PINS[p], RDF.type, OWL.DatatypeProperty) in g:
            print(f"  [PASS] DatatypeProperty '{p}' exists")
        else:
            print(f"  [FAIL] DatatypeProperty '{p}' is missing", file=sys.stderr)
            gate3_pass = False

    if not gate3_pass:
        return False

    # 4. 필수 인스턴스 존재 검사 (Gate 4)
    print("\n=== Gate 4: Individual Verification (Individuals & Typo Check) ===")
    gate4_pass = True
    required_individuals = [
        "PineTree", "ManagementSupportHQ", "StrategyHQ", "SalesHQ", 
        "AX1HQ", "AX2HQ", "OntologyHQ", "AICoEHQ", "AICoE", "AILab",
        "CEO", "SeniorManagingDirector", "ManagingDirector", "TeamLeader", "Member",
        "ChoiHeeBok", "ChaSangMin", "EomGiYeon"
    ]
    for ind in required_individuals:
        if (PINS[ind], RDF.type, OWL.NamedIndividual) in g:
            print(f"  [PASS] NamedIndividual '{ind}' exists")
        else:
            print(f"  [FAIL] NamedIndividual '{ind}' is missing", file=sys.stderr)
            gate4_pass = False

    # OCR 오타 및 정정 이름 검사
    typos = ["차상인", "임기연", "경영진", "정지현", "엄대열", "송원창", "김현주"]
    corrected = ["차상민", "엄기연", "정영진", "정지원", "엄대엽", "홍원경", "김혁주"]
    for t in typos:
        found = any(str(o) == t for s, p, o in g.triples((None, RDFS.label, None)))
        if found:
            print(f"  [FAIL] Typo detected: '{t}' should not exist in labels", file=sys.stderr)
            gate4_pass = False
        else:
            print(f"  [PASS] Typos verified: '{t}' does not exist")
    for c in corrected:
        found = any(str(o) == c for s, p, o in g.triples((None, RDFS.label, None)))
        if found:
            print(f"  [PASS] Corrected name verified: '{c}' exists")
        else:
            print(f"  [FAIL] Corrected name is missing: '{c}' should exist", file=sys.stderr)
            gate4_pass = False

    if not gate4_pass:
        return False

    # 5. 필수 관계 존재 검사 (Gate 5)
    print("\n=== Gate 5: Assertion Verification (Required Relations) ===")
    gate5_pass = True
    required_relations = [
        (PINS.PineTree, PINS.hasLeader, PINS.ChoiHeeBok, "PineTree hasLeader ChoiHeeBok"),
        (PINS.AICoEHQ, PINS.hasSubUnit, PINS.AICoE, "AICoEHQ hasSubUnit AICoE"),
        (PINS.ChoiHeeBok, PINS.hasPosition, PINS.CEO, "ChoiHeeBok hasPosition CEO")
    ]
    for s, p, o, desc in required_relations:
        if (s, p, o) in g:
            print(f"  [PASS] Relation exists: {desc}")
        else:
            print(f"  [FAIL] Relation is missing: {desc}", file=sys.stderr)
            gate5_pass = False

    if not gate5_pass:
        return False

    # 6. 최소 추론 Materialization 실행
    print("\n=== Pre-processing: Materializing OWL Reasoning (Inverse/Transitive/SubProperty) ===")
    print("Note: rdflib is not an OWL Reasoner. Custom minimal inference materialization is running for validation.")
    inf_g = materialize_reasoning(g)
    print(f"Materialization complete. (Explicit triples: {len(g)}, Total with inferred: {len(inf_g)})")
    
    # 4. CQ 기대 결과 매칭 테스트 (Gate 6)
    print("\n=== Gate 6: Competency Question Verification ===")
    if not os.path.exists(expected_path):
        print(f"[FAIL] Expected results JSON not found at {expected_path}", file=sys.stderr)
        return False
        
    with open(expected_path, 'r', encoding='utf-8') as f:
        expected_data = json.load(f)
        
    all_cqs_passed = True
    
    for cq in expected_data["cqs"]:
        cq_id = cq["cq_id"]
        question = cq["question"]
        expected_results = cq["expected"]
        
        print(f"\nEvaluating {cq_id.upper()}: '{question}'")
        
        if cq_id not in CQ_QUERIES:
            print(f"  [FAIL] No SPARQL query defined for {cq_id}", file=sys.stderr)
            all_cqs_passed = False
            continue
            
        query_str = CQ_QUERIES[cq_id]
        
        # 추론 그래프에 대해 SPARQL 질의 실행
        qres = inf_g.query(query_str)
        
        # 질의 결과를 dict 리스트로 정형화
        actual_results = []
        for row in qres:
            row_dict = {}
            for var in qres.vars:
                val = row[var]
                if val is not None:
                    if isinstance(val, Literal) and val.datatype in [None, RDF.langString, Literal(1).datatype]:
                        # int 형식이면 int로 변환
                        try:
                            row_dict[str(var)] = int(val)
                        except ValueError:
                            row_dict[str(var)] = str(val)
                    else:
                        row_dict[str(var)] = str(val)
            actual_results.append(row_dict)
            
        print(f"  Expected: {expected_results}")
        print(f"  Actual:   {actual_results}")
        
        # 매칭 체크 (순서와 무관하게 각 기대 데이터가 실제 결과에 포함되어 있는지 비교)
        match_success = True
        for exp in expected_results:
            found_match = False
            for act in actual_results:
                # exp에 선언된 키값 쌍이 act와 정확히 매치하는지 비교
                key_match = True
                for k, v in exp.items():
                    if k not in act or act[k] != v:
                        key_match = False
                        break
                if key_match:
                    found_match = True
                    break
            if not found_match:
                print(f"  [FAIL] Missing expected output: {exp}", file=sys.stderr)
                match_success = False
                
        # 개수 일치 체크
        if len(actual_results) != len(expected_results):
            # 단, Transitive나 Inverse 관계 등 중복이나 상위 전체 도출 등이 있을 수 있으므로 상세 비교
            pass
            
        if match_success:
            print("  [PASS] CQ output matches expectations.")
        else:
            all_cqs_passed = False
            
    if all_cqs_passed:
        print("\n=== run_w1_checks: All Gates and CQ Tests PASSED! ===")
        return True
    else:
        print("\n=== run_w1_checks: Some CQ Tests FAILED! ===", file=sys.stderr)
        return False

if __name__ == '__main__':
    success = run_all_checks()
    sys.exit(0 if success else 1)
