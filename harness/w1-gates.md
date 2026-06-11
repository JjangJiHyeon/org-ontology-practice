# W1 품질 관문 정의서 (W1 Quality Gates)

본 문서는 W1 단계 온톨로지 구축 및 검증을 완료하고 다음 단계(W2 RDF/SPARQL 등)로 전환하기 위해 만족해야 하는 7가지 품질 관문(Quality Gates)의 합격 기준을 명시합니다.

---

## Gate 1: 파일 구조 존재 (File Structure Check)
- **목표**: 프로젝트에 정의된 표준 디렉토리 구조 및 핵심 파일들이 유실 없이 지정된 위치에 존재하는지 검증합니다.
- **체크리스트**:
  - [ ] `ontology/org-2026.ttl` (온톨로지 원본 소스)
  - [ ] `ontology/org-2026.owl` (변환 산출물)
  - [ ] `data/org-2026-members.json` (조직도 정제 데이터)
  - [ ] `queries/w1-competency-questions.md` (SPARQL 설계서)
  - [ ] `docs/w1-design.md` (설계서)
  - [ ] `docs/w1-audit-report.md` (감사 보고서)
  - [ ] `docs/w1-patch-plan.md` (패치 계획서)
  - [ ] `scripts/convert_ontology.py` (변환 스크립트)
  - [ ] `scripts/validate_ontology.py` (유효성 스크립트)
  - [ ] `scripts/run_w1_checks.py` (통합 실행 스크립트)

---

## Gate 2: TTL 파싱 성공 (Turtle Parse Success)
- **목표**: `org-2026.ttl` 파일이 RDF 문법에 부합하여 파싱 오류 없이 메모리에 적재될 수 있는지 확인합니다.
- **체크리스트**:
  - [ ] `rdflib` 그래프 파서가 `org-2026.ttl`을 파싱할 때 `SyntaxError`나 예외가 발생하지 않아야 합니다.

---

## Gate 3: 필수 클래스 및 속성 존재 (Schema Verification)
- **목표**: 온톨로지 계약서([ontology-contract.md](file:///c:/Users/jihyeon/Desktop/ontology%20test/org-ontology-practice/harness/ontology-contract.md))에 서명된 필수 클래스 및 프로퍼티가 소스 내에 온전히 정의되어 있는지 점검합니다.
- **체크리스트**:
  - [ ] 클래스 8종(`Person`, `Position`, `OrganizationUnit`, `Company`, `Headquarters`, `Division`, `Center`, `Lab`) 정의 확인.
  - [ ] 객체 속성 7종(`hasLeader`, `leads`, `hasMember`, `memberOf`, `hasSubUnit`, `subUnitOf`, `hasPosition`) 정의 확인.
  - [ ] 데이터 속성 3종(`displayName`, `reportedHeadcount`, `year`) 정의 확인.

---

## Gate 4: 필수 인스턴스 존재 (Individual Verification)
- **목표**: 조직도 이미지에 등장하는 회사, 직급, 주요 임원 및 구성원 인스턴스가 모두 생성되었는지와 OCR 오류 정정 사안이 정상 처리되었는지 확인합니다.
- **체크리스트**:
  - [ ] 주요 인물 인스턴스 존재 확인 (최희복, 차상민 등).
  - [ ] 주요 조직 인스턴스 존재 확인 (경영지원본부, AX1본부, AI_CoE 등).
  - [ ] 주요 직급 인스턴스 존재 확인 (대표, 상무 등).
  - [ ] OCR 오타 인물(`차상인`, `임기연` 등)이 미존재하고 올바른 인물(`차상민`, `엄기연` 등)만 매핑되어 있는지 확인.

---

## Gate 5: 필수 관계 존재 (Assertion Verification)
- **목표**: 인스턴스 간 수동으로 명시되어야 하는 핵심 관계(역할, 소속, 직급)가 누락 없이 트리플로 선언되어 있는지 점검합니다.
- **체크리스트**:
  - [ ] `:PineTree :hasLeader :ChoiHeeBok` (대표자 지정)
  - [ ] `:AICoEHQ :hasSubUnit :AICoE` (하위 조직 지정)
  - [ ] `:ChoiHeeBok :hasPosition :CEO` (직급 지정)

---

## Gate 6: CQ 기대 결과 통과 (Competency Questions Test)
- **목표**: [cq-expected-results.json](file:///c:/Users/jihyeon/Desktop/ontology%20test/org-ontology-practice/harness/cq-expected-results.json)에 기술된 8가지 비즈니스 질의의 기대 결과가 SPARQL 쿼리 실행 결과와 일치하는지 검증합니다.
- **체크리스트**:
  - [ ] 명시적 사실 질의 통과.
  - [ ] 역관계, 하위속성, 이행성 전처리(Materialization) 후 추론 사실 질의 통과.

---

## Gate 7: Protege 로드 가능 (Protege Compatibility)
- **목표**: W3C OWL 표준 형식을 완벽히 준수하여 Protege 5.x 등 타 데스크톱 온톨로지 편집기에서 충돌 없이 로드 및 추론이 실행 가능한지 최종 검사합니다.
- **체크리스트**:
  - [ ] RDF/XML 변환 파일인 `org-2026.owl`이 유효하게 생성되었는지 확인.
  - [ ] Protege 로드 테스트 가이드([README.md](file:///c:/Users/jihyeon/Desktop/ontology%20test/org-ontology-practice/README.md))가 정상 작성되었는지 확인.
