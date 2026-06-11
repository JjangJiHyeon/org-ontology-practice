# PineTree 2026 회사 조직 온톨로지 실습 프로젝트 (W1, W2 & W3)

본 프로젝트는 2026 조직개편 정보를 기반으로 구축한 회사 조직 온톨로지 실습을 위한 저장소입니다.  
W1에서는 Protege 및 OWL/Turtle 기반 조직 온톨로지를 설계하여 기본 추론 규칙을 정의하였으며, W2에서는 이를 RDF 데이터셋으로 로드하고 SPARQL을 통해 Competency Questions(CQ) 8개에 대한 답을 직접 조회하는 실습을 진행했습니다. W3에서는 이를 Neo4j LPG(Label Property Graph) 구조로 변환하고 Cypher를 이용해 8대 CQ에 대한 질의와 가변 길이 경로 분석을 실습합니다.

---

## 1. 프로젝트 구조

```text
org-ontology-practice/
├── README.md                           # 프로젝트 개요 및 가이드 (본 파일)
├── requirements.txt                    # rdflib, neo4j 등 의존 라이브러리 명세
├── .env.example                        # Neo4j 접속 정보 템플릿
├── docs/
│   ├── w1-design.md                    # 온톨로지 설계 상세 설명서
│   ├── w1-audit-report.md              # W1 온톨로지 감사 결과서
│   ├── w1-patch-plan.md                # W1 온톨로지 수정 및 보완 패치 계획서
│   ├── w2-rdf-sparql.md                # W2 RDF/SPARQL 기술 설명서
│   └── w3-neo4j-cypher.md              # W3 LPG/Cypher 기술 설명서
├── ontology/
│   ├── org-2026.ttl                    # W1 온톨로지 원본 소스 (Turtle 포맷)
│   └── org-2026.owl                    # RDF/XML 변환 산출물 (Protege용)
├── neo4j/
│   ├── .env.example                    # Neo4j 서브폴더용 접속 정보 템플릿
│   ├── w3_seed.cypher                  # Neo4j 적재용 MERGE Cypher 스크립트
│   └── w3_clear.cypher                 # Neo4j 초기화용 DETACH DELETE Cypher 스크립트
├── harness/
│   ├── ontology-contract.md            # 핵심 스키마 규격 계약서
│   ├── naming-rules.md                 # 영문 ASCII 식별자 정책 및 Neo4j 변환 규칙
│   ├── validation-checklist.md         # 사전/사후 검증 상세 체크리스트
│   ├── cq-expected-results.json        # W1 CQ 8대 질문에 대한 기대값 데이터
│   ├── w1-gates.md                     # W1 최종 완료 조건 품질 관문 정의서
│   ├── w2-expected-results.json        # W2 CQ 8대 질문에 대한 기대값 데이터 (표준 컬럼명 적용)
│   ├── w2-gates.md                     # W2 최종 완료 조건 품질 관문 정의서
│   ├── w3-expected-results.json        # W3 CQ 8대 질문에 대한 기대값 데이터 (depth 정보 포함)
│   └── w3-gates.md                     # W3 최종 완료 조건 품질 관문 정의서
├── data/
│   ├── org-2026-members.json           # 향후 확장을 위한 조직도 정제 데이터 (JSON)
│   ├── w3-nodes.json                   # W3 LPG 노드 데이터 산출물
│   └── w3-relationships.json           # W3 LPG 관계 데이터 산출물
├── queries/
│   ├── w1-competency-questions.md      # 검증용 8대 CQ 및 SPARQL 쿼리 설계 (W1)
│   ├── w2/                             # W2 개별 SPARQL 실행 쿼리 파일 (.rq)
│   └── w3/                             # W3 개별 Cypher 실행 쿼리 파일 (.cypher)
│       ├── cq1_member_of.cypher
│       ├── cq2_ontology_leader.cypher
│       ├── cq3_leads_by_person.cypher
│       ├── cq4_executive_directors.cypher
│       ├── cq5_ai_coe_sub_units.cypher
│       ├── cq6_ax1_members.cypher
│       ├── cq7_reported_headcount.cypher
│       └── cq8_org_path.cypher
├── scripts/
│   ├── convert_ontology.py             # TTL -> OWL(RDF/XML) 파이썬 변환 스크립트
│   ├── validate_ontology.py            # 스키마 구성 요소 및 오타 미존재 유효성 검사 스크립트
│   ├── reasoning_utils.py              # 공통 최소 추론 Materialization 유틸리티 (W1/W2/W3 공유)
│   ├── run_w1_checks.py                # W1 통합 검증 실행기
│   ├── run_w2_sparql.py                # W2 SPARQL 검증 실행기
│   ├── export_w3_lpg.py                # W3 LPG 데이터 내보내기 스크립트
│   ├── run_w3_offline_checks.py        # W3 LPG 로컬 오프라인 검증 스크립트
│   └── run_w3_neo4j.py                 # W3 Neo4j 실시간 연동 검증 스크립트 (선택 실행)
└── tests/
    ├── test_ttl_parse.py               # Turtle 파일 파싱 유효성 단위 테스트
    ├── test_required_triples.py        # 필수 트리플 및 OCR 정정 상태 검증 단위 테스트
    ├── test_cq_queries.py              # W1 8대 CQ SPARQL 검증 단위 테스트
    ├── test_w2_sparql_queries.py       # W2 8대 CQ SPARQL 검증 단위 테스트
    └── test_w3_lpg_cypher.py           # W3 LPG 매핑 및 오프라인 검증 단위 테스트
```

---

## 2. 사전 준비 및 실행 방법

### 2.1 환경 설정
터미널을 열고 프로젝트 루트 디렉토리로 이동한 뒤, 의존성 패키지를 설치합니다.
```powershell
cd "c:\Users\jihyeon\Desktop\ontology test\org-ontology-practice"
pip install -r requirements.txt
```

### 2.2 검증 실행 명령어

1. **W1 통합 품질 검증**
   ```powershell
   python scripts/run_w1_checks.py
   ```

2. **W2 SPARQL 통합 검증 및 결과 대조**
   ```powershell
   python scripts/run_w2_sparql.py
   ```
   *`queries/w2/*.rq` 쿼리를 가동한 뒤, `harness/w2-expected-results.json` 기대값과 Set 기반으로 자동 대조합니다.*

3. **W3 LPG 내보내기 실행**
   ```powershell
   python scripts/export_w3_lpg.py
   ```
   *`ontology/org-2026.ttl` 데이터를 가공하여 `data/w3-*.json` 및 `neo4j/w3_*.cypher`를 생성합니다.*

4. **W3 오프라인 LPG 검증**
   ```powershell
   python scripts/run_w3_offline_checks.py
   ```
   *로컬 JSON 데이터를 파싱하여 CQ 8대 질문 결과를 오프라인 상에서 검증합니다.*

5. **W3 실시간 Neo4j 검증 (선택 실행)**
   ```powershell
   python scripts/run_w3_neo4j.py
   ```
   *`.env` 파일에 Neo4j 접속 자격 증명이 설정되어 있을 때, 데이터를 원격/로컬 DB에 업로드하고 직접 Cypher 쿼리를 실행하여 결과 검증합니다.*

6. **W3.5 원본 조직도 정합성 자동 검증 (신규)**
   ```powershell
   python scripts/audit_org_against_source.py
   ```
   *수동 작성한 원본 조직도 정답표(SOT) 파일과 TTL 및 LPG 산출물의 정합성을 자동 검증하고 오타를 스캔합니다.*

7. **Turtle 원본 $\rightarrow$ RDF/XML(OWL) 변환**
   ```powershell
   python scripts/convert_ontology.py
   ```

8. **단위 테스트 전체 가동 (W1/W2/W3/W3.5)**
   ```powershell
   python -m unittest discover tests
   ```

---

## 3. 추론 메커니즘 차이 안내

* **Protege + HermiT (OWL Reasoner 기반)**:
  - OWL 표준 시맨틱을 해석하여 실시간 추론을 가동하며, 모순 검사 및 관계성(Inverse, SubProperty, Transitive)을 시각적으로 검토할 수 있습니다.
* **Python rdflib 하네스 (자동화 빌드 검증)**:
  - `rdflib`는 추론기가 내장되지 않은 경량 라이브러리이므로 자동화된 테스트 환경(CI/CD 등)을 보장하기 위해 **W1/W2 공통 최소 추론 전처리(Materialization)** 로직([reasoning_utils.py](file:///c:/Users/jihyeon/Desktop/ontology%20test/org-ontology-practice/scripts/reasoning_utils.py))을 실행하여 메모리 그래프에 추론 트리플을 직접 주입한 뒤 질의를 검증합니다.

---

## 4. Protege에서 확인 및 검증할 항목

### 4.1 파일 로드
1. Protege를 실행합니다.
2. `File` -> `Open...`을 선택하여 `ontology/org-2026.ttl` 혹은 `ontology/org-2026.owl` 파일을 엽니다.

### 4.2 추론 엔진(Reasoner) 활성화
1. 상단 메뉴에서 `Reasoner`를 클릭합니다.
2. **`HermiT`**를 선택합니다.
3. **`Start Reasoner`**를 클릭하여 추론을 실행합니다.

---

## 5. W1, W2 & W3 동결(Freeze) 기준

### W1 Freeze 기준
W1 결과물에 대해 다음 4가지 동결 기준을 모두 만족해야 합니다.
- [x] `python scripts/run_w1_checks.py` PASS
- [x] `python -m unittest discover tests` PASS
- [x] `python scripts/convert_ontology.py` PASS
- [x] Protege 로드 호환성 검증

### W2 Freeze 기준
W2 결과물에 대해 다음 6가지 동결 기준을 모두 만족해야 합니다.
- [x] **`python scripts/run_w1_checks.py` PASS** (W1 회귀 테스트 통과)
- [x] **`python scripts/run_w2_sparql.py` PASS** (W2 SPARQL 검증 통과)
- [x] **`python -m unittest discover tests` PASS** (W1/W2 단위 테스트 전체 통과)
- [x] **`queries/w2/*.rq` 쿼리 파일 8개 존재**
- [x] **`w2-expected-results.json` 기대값 일치**
- [x] **`docs/w2-rdf-sparql.md` 작성 완료**

### W3 Freeze 기준
W3 결과물에 대해 다음 9가지 동결 기준을 모두 만족해야 합니다.
- [x] **`python scripts/run_w1_checks.py` PASS** (W1 회귀 테스트 통과)
- [x] **`python scripts/run_w2_sparql.py` PASS** (W2 회귀 테스트 통과)
- [x] **`python scripts/export_w3_lpg.py` PASS** (LPG 데이터셋 및 Cypher 파일 정상 생성)
- [x] **`python scripts/run_w3_offline_checks.py` PASS** (오프라인 그래프 8대 CQ 검증 통과)
- [x] **`python -m unittest discover tests` PASS** (W1/W2/W3 단위 테스트 전체 통과)
- [x] **`queries/w3/*.cypher` 쿼리 파일 8개 존재**
- [x] **`w3-expected-results.json` 기대값 일치 (depth 명세 반영)**
- [x] **`docs/w3-neo4j-cypher.md` 작성 완료**
- [x] **`scripts/run_w3_neo4j.py` (선택적 실시간 검증 가이드 추가)**

### W3.5 정합성 검증 Freeze 기준
W3.5 결과물에 대해 다음 5가지 동결 기준을 모두 만족해야 합니다.
- [x] **`python scripts/audit_org_against_source.py` PASS** (정답표 전수 감사 통과)
- [x] **`python -m unittest discover tests` PASS** (단위 테스트 23개 전체 통과)
- [x] **`harness/org-source-of-truth.json` 수동 작성 완료**
- [x] **`docs/org-source-audit.md` 기술 문서 작성 완료**
- [x] **기존 W1/W2/W3 검증 스크립트 PASS 유지**

---

## 6. 향후 로드맵 (W3 ~ W5)

- **W3 Neo4j/Cypher 및 W3.5 정합성 검증 (완료)**: 온톨로지를 LPG로 매핑하여 Cypher 가변 길이 쿼리를 실습하고, 원본 조직도와의 정합성 검증 하네스를 자동화 완료했습니다.
- **W4 GraphRAG**: 온톨로지 구조 기반의 그래프 데이터를 LLM에 컨텍스트로 결합하여 도메인 특화 RAG를 구현합니다.
- **W5 PoC**: 최종 인사 데이터 및 계층 지식을 웹 시각화 형태로 연동하는 PoC 서비스를 배포합니다.
