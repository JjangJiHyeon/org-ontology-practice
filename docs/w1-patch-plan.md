# 회사 조직 온톨로지 W1 패치 계획서 (Patch Plan)

본 패치 계획서는 W1 감사 보고서([w1-audit-report.md](file:///c:/Users/jihyeon/Desktop/ontology%20test/org-ontology-practice/docs/w1-audit-report.md))의 분석 결과를 바탕으로, 프로젝트 소스코드의 수정이 필요한 영역 및 보완 계획을 수립한 문서입니다.

---

## 1. 온톨로지 원본 소스 (`org-2026.ttl`) 패치 여부

- **진단**: 
  - 기본 네임스페이스(`http://example.org/pins#`), 영문 ASCII ID와 한글 label의 분리, Object Properties의 역관계 및 하위속성/이행성 정의, 데이터 속성 `reportedHeadcount`, OCR 정정 상태가 이미 원본 파일에 완벽하게 반영되어 있습니다.
- **결정**: 
  - **`org-2026.ttl` 원본 파일에 대한 수정(패치)은 불필요**합니다.
  - 임의의 대규모 수정 없이 기존 온톨로지 명세를 그대로 유지합니다.

---

## 2. 하네스(Harness) 인프라 구축 및 검증 계획

온톨로지 소스는 정상이지만, W2~W5로 확장할 때 발생할 수 있는 잠재적 스키마 변형이나 규칙 위반을 감지하기 위해 아래와 같은 하네스 구조를 추가로 생성합니다.

### 2.1 신규 추가 폴더 및 파일 구조
- `harness/` (규정 및 테스트 기대 결과 정의)
  - `ontology-contract.md` (W1~W5 기본 스키마 계약)
  - `naming-rules.md` (명명 규칙 및 Neo4j 매핑)
  - `validation-checklist.md` (검증 체크리스트)
  - `cq-expected-results.json` (ID/label 페어가 포함된 CQ 기대결과)
  - `w1-gates.md` (W1 완료 조건 게이트 정의)
- `scripts/` (유효성 검사 및 추론 빌드 엔진)
  - `validate_ontology.py` (rdflib 기반 데이터 존재 및 오타 배제 유효성 검사)
  - `run_w1_checks.py` (최소 범위 추론 로직 적용 및 전체 유효성 테스트 실행기)
- `tests/` (단위 테스트 프레임워크 연동)
  - `test_ttl_parse.py` (Turtle 문법 파싱 단위 테스트)
  - `test_required_triples.py` (필수 클래스/속성/인스턴스 존재 여부, OCR 정정 상태 검사 단위 테스트)
  - `test_cq_queries.py` (SPARQL 질의 결과와 기대값 일치 단위 테스트 - 명시/추론 그래프 구분)

---

## 3. 작업 순서
1. `harness/` 설정 규정 문서 및 기대결과 JSON 작성.
2. `scripts/` 검증 및 추론 엔진 구현.
3. `tests/` 단위 테스트 코드 구현.
4. `README.md`에 하네스 구동 가이드 추가.
5. `run_w1_checks.py`를 실행하여 모든 품질 관문(Gate)을 통과하는지 검증.
