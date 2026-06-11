# PineTree 2026 회사 조직 온톨로지 실습 프로젝트 (W1)

본 프로젝트는 2026 조직개편 정보를 기반으로 구축한 회사 조직 온톨로지 실습을 위한 W1 저장소입니다.  
W1의 주요 목표는 Protege 및 OWL/Turtle 기반 조직 온톨로지를 설계하여, 기본 추론 규칙(역관계, 하위 속성, 이행적 속성)을 적용하고 이를 품질 보증 하네스(Harness Engineering) 체계를 통해 검증하는 것입니다.

---

## 1. 프로젝트 구조

```text
org-ontology-practice/
├── README.md                           # 프로젝트 개요 및 가이드 (본 파일)
├── docs/
│   ├── w1-design.md                    # 온톨로지 설계 상세 설명서
│   ├── w1-audit-report.md              # 1차 온톨로지 감사 결과서
│   └── w1-patch-plan.md                # 온톨로지 수정 및 보완 패치 계획서
├── ontology/
│   ├── org-2026.ttl                    # W1 온톨로지 원본 소스 (Turtle 포맷)
│   └── org-2026.owl                    # RDF/XML 변환 산출물 (Protege용)
├── harness/
│   ├── ontology-contract.md            # W1~W5 변경 불가 핵심 스키마 명세
│   ├── naming-rules.md                 # 영문 ASCII 식별자 정책 및 Neo4j 변환 규칙
│   ├── validation-checklist.md         # 사전/사후 검증 상세 체크리스트
│   ├── cq-expected-results.json        # 8대 CQ 질의에 대한 기대 데이터 정의 (ID/label 페어)
│   └── w1-gates.md                     # W1 최종 완료 조건 품질 관문 정의서
├── data/
│   └── org-2026-members.json           # 향후 확장을 위한 조직도 정제 데이터 (JSON)
├── queries/
│   └── w1-competency-questions.md      # 검증용 8대 CQ 및 SPARQL 쿼리 설계
├── scripts/
│   ├── convert_ontology.py             # TTL -> OWL(RDF/XML) 파이썬 변환 스크립트
│   ├── validate_ontology.py            # 스키마 구성 요소 및 오타 미존재 유효성 검사 스크립트
│   └── run_w1_checks.py                # 최소 추론 Materialization 및 CQ 테스트 통합 실행기
└── tests/
    ├── test_ttl_parse.py               # Turtle 파일 파싱 유효성 단위 테스트
    ├── test_required_triples.py        # 필수 트리플 및 OCR 정정 상태 검증 단위 테스트
    └── test_cq_queries.py              # 명시/추론 그래프별 8대 CQ SPARQL 검증 단위 테스트
```

---

## 2. 사전 준비 및 실행 방법

실습 및 테스트 실행을 위해 터미널(PowerShell 혹은 CMD)을 열고 프로젝트 루트 디렉토리로 이동합니다.
```powershell
cd "c:\Users\jihyeon\Desktop\ontology test\org-ontology-practice"
```

### 2.1 Python 변환 및 검증 실행 명령어

Harness Engineering 검증은 아래의 명령어를 순서대로 실행하여 수행합니다.

1. **온톨로지 핵심 구성 요소 유효성 검증**
   ```powershell
   python scripts/validate_ontology.py
   ```
   *필수 클래스/속성/인스턴스가 누락 없이 존재하는지 확인하고, OCR 오타 데이터가 배제되었는지 검증합니다.*

2. **Turtle 원본 $\rightarrow$ RDF/XML(OWL) 변환**
   ```powershell
   python scripts/convert_ontology.py
   ```
   *원본 `org-2026.ttl`을 파싱하여 Protege 호환용 `org-2026.owl`을 빌드 및 갱신합니다.*

3. **통합 품질 검증 (최소 추론 및 CQ 결과 매칭)**
   ```powershell
   python scripts/run_w1_checks.py
   ```
   *W1 수준 최소 추론을 적용한 뒤, `harness/cq-expected-results.json`에 정의된 기대 결과와 SPARQL 질의 결과를 자동 비교합니다.*

4. **단위 테스트 프레임워크 전체 실행**
   ```powershell
   python -m unittest discover tests
   ```
   *`tests/` 내의 모든 unittest 규격을 가동하여 개별 테스트 케이스(구문, 필수 트리플, 명시/추론 쿼리 구분 테스트 등)를 자동 검증합니다.*

---

## 3. 추론 메커니즘 차이 안내

품질 검증을 실행할 때 아래 두 환경의 기술적 차이를 인지해야 합니다.

* **Protege + HermiT (OWL Reasoner 기반)**:
  - 데스크톱 Protege GUI 환경에서 동작합니다.
  - OWL 표준 시맨틱을 완벽하게 해석하여 실시간 추론을 가동하며, 모순이 없는지(Consistency)와 복잡한 온톨로지 추론(Inverse, SubProperty, Transitive)을 연동하여 시각적으로 검토할 수 있습니다.
* **Python rdflib 하네스 (자동화 빌드 검증)**:
  - `rdflib`는 추론기가 내장되지 않은 경량 라이브러리이므로 자동화된 테스트 환경(CI/CD 등)을 보장하기 위해 **W1 맞춤형 최소 추론 전처리(Materialization)** 로직을 `scripts/run_w1_checks.py`에 직접 가동합니다.
  - 가동되는 전처리 추론은 다음과 같습니다:
    - `hasLeader` $\rightarrow$ `hasMember` (하위 속성 전개)
    - `hasLeader` $\leftrightarrow$ `leads`, `hasMember` $\leftrightarrow$ `memberOf`, `hasSubUnit` $\leftrightarrow$ `subUnitOf` (역관계 생성)
    - `subUnitOf` 및 `hasSubUnit` (전이적 계층 클로저 계산)

---

## 4. Protege에서 확인 및 검증할 항목

### 4.1 파일 로드
1. Protege를 실행합니다.
2. `File` -> `Open...`을 선택하여 `ontology/org-2026.ttl` 혹은 `ontology/org-2026.owl` 파일을 엽니다.

### 4.2 추론 엔진(Reasoner) 활성화
1. 상단 메뉴에서 `Reasoner`를 클릭합니다.
2. **`HermiT`**를 선택합니다.
3. **`Start Reasoner`**를 클릭하여 추론을 실행합니다.

### 4.3 추론 결과 확인 포인트
추론 엔진이 동작하면 Protege의 개체 탭에서 배경이 **노란색(주황색)**으로 변한 영역들이 자동으로 추론된 관계입니다. 아래의 시나리오를 직접 확인해 보세요.

1. **역관계 (Inverse Property) 추론**:
   - `Individuals` 탭에서 `ChaSangMin` (차상민) 인물을 선택합니다.
   - Property assertions 영역에서 `leads` 관계로 `OntologyHQ` (온톨로지본부)가 자동으로 노란색 박스로 지정되어 있는지 확인합니다.
2. **하위 속성 (SubProperty) 추론**:
   - `Individuals` 탭에서 `AX1HQ` (AX1본부)를 선택합니다.
   - Property assertions 영역의 `hasMember` 목록에 본부장인 `HanJungHoon` (한정훈) 상무가 포함되어 있는지 확인합니다.
3. **전이적 속성 (Transitive Property) 추론**:
   - `AICoE` (AI_CoE) 센터 인스턴스를 선택합니다.
   - Property assertions 영역의 `subUnitOf` 목록에 직속 상위 조직인 `AICoEHQ` 외에 최상위 조직인 `PineTree` (파인트리)가 포함되어 있는지 확인합니다.

---

## 5. W1 Freeze 기준

W2(RDF/SPARQL) 단계로 넘어가기 전, W1 결과물에 대해 다음 4가지 동결(Freeze) 기준을 모두 만족해야 합니다.

- [x] **`python scripts/run_w1_checks.py` PASS** (Gate 1~6 통합 검증 통과)
- [x] **`python -m unittest discover tests` PASS** (12개 단위 테스트 전체 성공)
- [x] **`python scripts/convert_ontology.py` PASS** (에러 없이 `org-2026.owl` 재생성 성공)
- [x] **Protege 로드 호환성 검증** (Protege에서 `org-2026.owl` 또는 `org-2026.ttl`을 열고 Reasoner 구동 시 오류 미발생)

---

## 6. 향후 로드맵 (W2 ~ W5)

- **W2 RDF/SPARQL**: 본 온톨로지 트리플 데이터를 Apache Jena Fuseki 등의 Graph DB에 올려 SPARQL 엔드포인트를 구현합니다.
- **W3 Neo4j/Cypher**: 온톨로지의 노드와 관계를 Labeled Property Graph(LPG) 모델로 변환하여 Cypher를 활용한 고성능 다이어그램 쿼리를 구성합니다.
- **W4 GraphRAG**: 온톨로지 구조 기반의 그래프 데이터를 LLM에 컨텍스트로 결합하여 도메인 특화 RAG를 구현합니다.
- **W5 PoC**: 최종 인사 데이터 및 계층 지식을 웹 시각화 형태로 연동하는 PoC 서비스를 배포합니다.
