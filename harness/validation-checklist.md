# 회사 조직 온톨로지 검증 체크리스트 (Validation Checklist)

본 체크리스트는 온톨로지 파일의 무결성과 비즈니스 요구사항 부합 여부를 확인하기 위해 Protege 로드 전후, 그리고 빌드 파이프라인에서 수동/자동으로 검증해야 하는 핵심 체크포인트들을 정리한 문서입니다.

---

## 1. Protege 로드 전 확인 사항 (사전 검증)

온톨로지 편집 및 로드 전 아래 사항이 구문/문법적으로 올바른지 확인해야 합니다.

- [ ] **구문 유효성 검사 (Syntax Check)**:
  - Turtle 파일(`org-2026.ttl`)에 괄호 유실, 세미콜론(`;`) 누락, 마침표(`.`) 오용 등이 없는지 확인합니다.
  - 파이썬 스크립트(`python scripts/convert_ontology.py`)를 가동하여 파싱 에러 없이 RDF/XML 포맷의 `.owl` 파일이 성공적으로 구워지는지 확인합니다.
- [ ] **접두어(Prefix) 및 기본 URI 확인**:
  - 기본 URI가 `<http://example.org/pins>`로 올바르게 선언되었는지 확인합니다.
  - `@prefix : <http://example.org/pins#>` 네임스페이스가 상단에 지정되었는지 확인합니다.
- [ ] **데이터 프로퍼티 정합성 검사**:
  - 기존의 `headcount` 속성이 소스 상에 남아있는지 검사하고, 모두 `reportedHeadcount`로 대체 적용되었는지 확인합니다.
- [ ] **OCR 오류 단어 검사**:
  - 온톨로지 파일 내에 `차상인`, `임기연`, `경영진`, `정지현`, `엄대열`, `송원창`, `김현주` 텍스트(ID 혹은 레이블)가 존재하지 않는지 텍스트 검색을 수행합니다.

---

## 2. Protege 로드 후 및 OWL 추론 검증 (Reasoner 구동 검증)

Protege에 로드한 직후 및 Reasoner 구동 후 다음 사항이 올바르게 나타나는지 검사합니다.

- [ ] **온톨로지 일관성(Consistency) 검증**:
  - Protege 상단 메뉴 `Reasoner` -> `HermiT` 선택 후 `Start Reasoner`를 가동했을 때, 콘솔이나 팝업창에 오류나 모순(Inconsistency) 경고가 발생하지 않는지 확인합니다.
- [ ] **역관계(InverseOf) 추론 결과 검증**:
  - `leads` 관계 추론: 임의의 부서 책임자(예: `:ChaSangMin`)를 선택했을 때, Reasoner 가동 후 `leads` 관계에 해당 본부(`:OntologyHQ`)가 노란색 박스로 추론되어 있는지 확인합니다.
  - `memberOf` 관계 추론: 특정 구성원(예: `:JeongYeongJin`)을 선택했을 때, `memberOf` 관계에 의해 반대 방향인 `:AX1HQ`가 구성원을 가지는(`hasMember`) 관계로 추론되는지 확인합니다.
- [ ] **하위 속성(SubProperty) 추론 결과 검증**:
  - `hasLeader` $\sqsubseteq$ `hasMember` 관계가 성립하므로, 각 본부(예: `:SalesHQ`)의 `hasMember` 관계 리스트에 본부장인 `:LeeJaeSang`이 자동으로 포함되어 노란색 박스로 추론되는지 확인합니다.
- [ ] **이행성(Transitivity) 추론 결과 검증**:
  - `:AICoE` 센터는 `:AICoEHQ`의 하위 조직(`subUnitOf`)이고, `:AICoEHQ`는 `:PineTree` 회사의 하위 조직입니다. Reasoner 구동 시 `:AICoE` 인스턴스의 `subUnitOf` 관계 목록에 `:PineTree`가 자동으로 노란색 박스로 유도되는지 확인합니다.

---

## 3. CQ (Competency Questions) 검증 체크포인트

온톨로지 지식에 대해 SPARQL 질의를 하거나 테스트 스크립트 실행 시 8대 CQ에 대한 기대 결과가 다음과 같이 만족되는지 최종 확인합니다.

1. **CQ 1 (유지현 소속)**: `YooJiHyeon`이 `AICoE`에 직접 소속(`memberOf`)되어 있는지 확인.
2. **CQ 2 (온톨로지본부장)**: `OntologyHQ`의 책임자(`hasLeader`)가 `ChaSangMin`인지 확인.
3. **CQ 3 (차상민 리더십)**: `ChaSangMin`이 `OntologyHQ`를 이끌고 있는지(`leads`) 확인 (추론 확인).
4. **CQ 4 (상무 직급자)**: `ManagingDirector` 직급을 가진 개체가 최희복, 김은철, 이정숙을 제외한 5명(이재상, 한정훈, 이수용, 차상민, 엄기연)으로 정확히 잡히는지 확인.
5. **CQ 5 (AI CoE본부 하위)**: `AICoEHQ` 산하 하위 조직(`hasSubUnit`)으로 `AICoE`와 `AILab`이 검출되는지 확인.
6. **CQ 6 (AX1본부 구성원)**: `AX1HQ`의 구성원(`hasMember`) 조회 시, 본부장인 `HanJungHoon`을 포함하여 총 10명이 잡히는지 확인 (subProperty 추론).
7. **CQ 7 (본부별 인원)**: `AX1HQ`가 10명, `AX2HQ`가 9명, `OntologyHQ`가 9명 등으로 `reportedHeadcount` 속성이 올바르게 매핑되어 조회되는지 확인.
8. **CQ 8 (유지현 상위 경로)**: `YooJiHyeon`의 소속 조직 경로를 추적했을 때, 직속 `AICoE`뿐만 아니라 `AICoEHQ`와 최상위 `PineTree`까지 `subUnitOf` 관계망에 잡히는지 확인 (Transitive 추론).
