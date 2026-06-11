# W2 품질 관문 정의서 (W2 Quality Gates)

본 문서는 W2 RDF/SPARQL 실습 단계의 품질 보증 및 동결(Freeze) 승인을 받기 위해 통과해야 하는 7가지 품질 관문(Quality Gates)의 합격 기준을 정의합니다.

---

## Gate 1: W1 Freeze 상태 유지 (W1 Regression Check)
- **목표**: W2 추가 작업으로 인해 기존 W1 산출물의 무결성이 훼손되지 않았는지 보증합니다.
- **합격 기준**:
  - [ ] `python scripts/run_w1_checks.py` 실행 시 모든 W1 Gate 1~6이 예외 없이 `PASS`되어야 합니다.

---

## Gate 2: W2 쿼리 파일 8개 존재 (SPARQL Files Check)
- **목표**: 8대 Competency Question(CQ)에 대응하는 SPARQL 쿼리 파일이 표준화된 경로와 파일명으로 정확히 구현되었는지 확인합니다.
- **합격 기준**:
  - [ ] `queries/w2/` 폴더 내에 `cq1_member_of.rq`부터 `cq8_org_path.rq`까지 8개 파일이 누락 없이 존재해야 합니다.

---

## Gate 3: TTL RDF 파싱 성공 (RDF Parsing Success)
- **목표**: `ontology/org-2026.ttl` 파일이 RDF 포맷의 그래프 데이터로서 파서(`rdflib`)에 의해 문법적 결함 없이 완벽히 로드되는지 확인합니다.
- **합격 기준**:
  - [ ] RDF 그래프 빌드 과정에서 인코딩 혹은 Syntax 오류가 발생하지 않아야 합니다.

---

## Gate 4: SPARQL 쿼리 실행 성공 (SPARQL Query Execution)
- **목표**: 작성된 8개의 `.rq` 파일 구문이 SPARQL 1.1 표준 문법을 충족하며, `rdflib` 질의 가상 머신에서 정상적으로 실행 및 데이터 반환이 이루어지는지 검증합니다.
- **합격 기준**:
  - [ ] 각 쿼리 실행 시 SPARQL 구문 오류(Syntax Error) 없이 정상적인 결과 집합(Result Set)을 도출해야 합니다.

---

## Gate 5: CQ Expected Results 일치 (Expected Results Match)
- **목표**: 실행된 SPARQL 결과 값이 `harness/w2-expected-results.json`에 정의된 기댓값(ASCII ID 및 한글 label 페어)과 완벽히 일치하는지 확인합니다.
- **합격 기준**:
  - [ ] 표준 컬럼명(`person_id`, `person_label`, `organization_id`, `organization_label` 등)을 사용하여 조회되어야 합니다.
  - [ ] 결과 순서에 영향을 받지 않도록 Set 기반으로 대조 시 기대 결과 목록과 100% 매칭되어야 합니다.
  - [ ] CQ 8은 정렬된 경로가 아닌, 유지현의 상위 조직 목록 전체가 조회(AICoEHQ, PineTree)되는 것을 확인합니다.

---

## Gate 6: unittest 통과 (Unit Tests Success)
- **목표**: CI/CD 혹은 로컬 자동 테스트 환경에서 검증할 수 있는 단위 테스트 프레임워크가 구성되어 정상 작동하는지 보증합니다.
- **합격 기준**:
  - [ ] `python -m unittest discover tests` 구동 시 W1 및 W2 단위 테스트 전체가 성공(`OK`)해야 합니다.

---

## Gate 7: README 또는 docs에 W2 실행 방법 문서화 (Documentation Complete)
- **목표**: 개발자 혹은 사용자가 W2 환경을 설정하고 검증을 손쉽게 수행할 수 있도록 기술 가이드를 최신화합니다.
- **합격 기준**:
  - [ ] `docs/w2-rdf-sparql.md` 내에 RDF 개념, SPARQL 쿼리, 명시/추론 차이가 상세 설명되어야 합니다.
  - [ ] `README.md`에 W2 검증 실행 가이드 및 명령어(`python scripts/run_w2_sparql.py`)가 추가되어야 합니다.
