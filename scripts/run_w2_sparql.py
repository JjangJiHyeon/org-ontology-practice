import os
import sys
import json
from rdflib import Graph, Namespace, RDF, Literal

# 프로젝트 루트 경로를 sys.path에 추가하여 scripts 모듈 검색 보장
script_dir = os.path.dirname(os.path.abspath(__file__))
project_dir = os.path.dirname(script_dir)
if project_dir not in sys.path:
    sys.path.insert(0, project_dir)

from scripts.reasoning_utils import materialize_reasoning

PINS = Namespace("http://example.org/pins#")

def run_w2_checks():
    ttl_path = os.path.join(project_dir, 'ontology', 'org-2026.ttl')
    expected_path = os.path.join(project_dir, 'harness', 'w2-expected-results.json')
    queries_dir = os.path.join(project_dir, 'queries', 'w2')
    
    # 1. 로드 및 파싱
    g = Graph()
    try:
        g.parse(ttl_path, format="turtle")
        print("[PASS] org-2026.ttl parsed successfully (W2)")
    except Exception as e:
        print(f"[FAIL] Failed to parse org-2026.ttl: {e}", file=sys.stderr)
        return False
        
    # 2. 최소 추론 적용
    inf_g = materialize_reasoning(g)
    print(f"Materialization complete. Inferred graph has {len(inf_g)} triples.")
    
    # 3. 기대 결과 로드
    if not os.path.exists(expected_path):
        print(f"[FAIL] Expected results JSON not found at {expected_path}", file=sys.stderr)
        return False
    with open(expected_path, 'r', encoding='utf-8') as f:
        expected_data = json.load(f)
        
    # 4. 각 CQ 쿼리 가동
    all_passed = True
    failed_cqs = []
    
    for cq in expected_data["cqs"]:
        cq_id = cq["cq_id"]
        question = cq["question"]
        expected_results = cq["expected"]
        
        print(f"\n==================================================")
        print(f"Evaluating {cq_id.upper()}: '{question}'")
        print(f"==================================================")
        
        # 쿼리 파일 찾기
        matched_files = [f for f in os.listdir(queries_dir) if f.startswith(cq_id + "_") and f.endswith(".rq")]
        if not matched_files:
            print(f"  [FAIL] No SPARQL query file found for {cq_id} in {queries_dir}", file=sys.stderr)
            all_passed = False
            failed_cqs.append(cq_id)
            continue
            
        query_file = os.path.join(queries_dir, matched_files[0])
        with open(query_file, 'r', encoding='utf-8') as qf:
            query_str = qf.read()
            
        # 쿼리 실행
        try:
            qres = inf_g.query(query_str)
        except Exception as e:
            print(f"  [FAIL] Query execution error for {cq_id}: {e}", file=sys.stderr)
            all_passed = False
            failed_cqs.append(cq_id)
            continue
            
        # 결과 파싱
        actual_results = []
        for row in qres:
            row_dict = {}
            for var in qres.vars:
                val = row[var]
                if val is not None:
                    # int 형식이면 int로 변환
                    if isinstance(val, Literal) and val.datatype in [None, RDF.langString, Literal(1).datatype]:
                        try:
                            row_dict[str(var)] = int(val)
                        except ValueError:
                            row_dict[str(var)] = str(val)
                    else:
                        row_dict[str(var)] = str(val)
            actual_results.append(row_dict)
            
        print(f"  Expected: {expected_results}")
        print(f"  Actual:   {actual_results}")
        
        # Set 기반 매칭 검사
        match_success = True
        
        # 1. 기대 결과 목록이 실제 결과 목록에 다 들어있는지
        for exp in expected_results:
            found_match = False
            for act in actual_results:
                key_match = True
                for k, v in exp.items():
                    val_act = str(act.get(k, "")).strip() if isinstance(act.get(k), str) else act.get(k)
                    val_exp = str(v).strip() if isinstance(v, str) else v
                    if val_act != val_exp:
                        key_match = False
                        break
                if key_match:
                    found_match = True
                    break
            if not found_match:
                print(f"  [FAIL] Missing expected row: {exp}", file=sys.stderr)
                match_success = False
                
        # 2. 개수가 완벽히 일치하는지
        if len(actual_results) != len(expected_results):
            print(f"  [FAIL] Row count mismatch: Expected {len(expected_results)}, got {len(actual_results)}", file=sys.stderr)
            match_success = False
            
        if match_success:
            print(f"  [PASS] {cq_id.upper()} passed.")
        else:
            all_passed = False
            failed_cqs.append(cq_id)
            
    print("\n==================================================")
    if all_passed:
        print("W2 SPARQL checks PASSED")
        return True
    else:
        print(f"W2 SPARQL checks FAILED for CQs: {', '.join(failed_cqs)}", file=sys.stderr)
        return False

if __name__ == '__main__':
    success = run_w2_checks()
    sys.exit(0 if success else 1)
