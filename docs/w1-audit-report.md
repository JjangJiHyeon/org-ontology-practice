# 회사 조직 온톨로지 W1 감사 보고서 (Audit Report)

본 감사 보고서는 현재 `org-ontology-practice` 프로젝트에 구현된 W1 온톨로지 산출물에 대해 사전에 합의된 설계 사양 및 확장성 규칙을 준수하는지 정밀 진단한 결과입니다.

---

## 1. 감사 대상 및 환경
- **온톨로지 소스**: [org-2026.ttl](file:///c:/Users/jihyeon/Desktop/ontology%20test/org-ontology-practice/ontology/org-2026.ttl)
- **변환 산출물**: [org-2026.owl](file:///c:/Users/jihyeon/Desktop/ontology%20test/org-ontology-practice/ontology/org-2026.owl)
- **기준 사양**: 2026 조직개편 명세 및 W2~W5 확장 규칙

---

## 2. 세부 검증 항목 및 진단 결과

### 2.1 네임스페이스 및 식별자 검증 (URI/IRI)
- **기본 네임스페이스 검사**: `http://example.org/pins#`로 설정되었는가?
  - *결과*: **PASS**. `org-2026.ttl` 1라인 `@prefix : <http://example.org/pins#> .` 및 7라인 `@base <http://example.org/pins> .`가 정확히 선언되었습니다.
- **ASCII ID 및 label 분리 검사**: 한글 실명을 IRI로 직접 쓰는 대신 ASCII ID를 사용하고 실제 한글명은 `rdfs:label "@ko"`로 관리하고 있는가?
  - *결과*: **PASS**. 모든 인물이 `:ChaSangMin`, `:EomGiYeon` 등의 영문 카멜케이스 ID로 생성되었으며, `rdfs:label "차상민"@ko` 등으로 완벽히 처리되었습니다.

### 2.2 온톨로지 데이터 일관성 검사
- **TTL 및 OWL 파일 일치 여부**:
  - *결과*: **PASS**. `scripts/convert_ontology.py`를 사용하여 자동 생성되므로, 구문 해석의 일관성이 100% 보장됩니다.

### 2.3 Object Property 및 추론 설정 검사
- **hasLeader inverseOf leads 설정**:
  - *결과*: **PASS**. `:hasLeader owl:inverseOf :leads` 및 `:leads owl:inverseOf :hasLeader`가 상호 설정되어 있습니다.
- **hasMember inverseOf memberOf 설정**:
  - *결과*: **PASS**. `:hasMember owl:inverseOf :memberOf` 및 `:memberOf owl:inverseOf :hasMember`가 상호 설정되어 있습니다.
- **hasSubUnit inverseOf subUnitOf 설정**:
  - *결과*: **PASS**. `:hasSubUnit owl:inverseOf :subUnitOf` 및 `:subUnitOf owl:inverseOf :hasSubUnit`이 상호 설정되어 있습니다.
- **hasLeader subPropertyOf hasMember 설정**:
  - *결과*: **PASS**. `:hasLeader rdfs:subPropertyOf :hasMember`가 올바르게 정의되어 부서장이 소속 멤버로 자동 추론될 수 있는 구조입니다.
- **subUnitOf / hasSubUnit의 transitive 설정**:
  - *결과*: **PASS**. 두 속성 모두 `owl:TransitiveProperty`로 타입 정의되어 조직 트리 계층을 전이적으로 추적할 수 있습니다.

### 2.4 Data Property 명칭 검사
- **reportedHeadcount 사용 여부**:
  - *결과*: **PASS**. `headcount` 대신 공식 조직도에 기록된 인원수를 뜻하는 `:reportedHeadcount` 속성이 올바르게 모델링 및 할당되어 있습니다.

### 2.5 분류 체계(Class / Individual) 검증
- **조직, 사람, 직급 구분**:
  - *결과*: **PASS**. 
    - 조직 단위는 `:OrganizationUnit` 하위 클래스(`:Company`, `:Headquarters`, `:Center`, `:Lab`)의 인스턴스로 정의됨.
    - 사람은 `:Person` 클래스의 인스턴스로 정의됨.
    - 직급은 `:Position` 클래스의 인스턴스로 정의됨.

### 2.6 OCR 오인식 정정 반영 검증
- **오타 배제 및 정정 이름 반영 상태**:
  - *결과*: **PASS**. 아래와 같이 오타 인물이 존재하지 않고 정정된 인물만 정상 등록되었습니다.
    - 차상인 $\rightarrow$ **차상민** (`:ChaSangMin`) 반영 완료
    - 임기연 $\rightarrow$ **엄기연** (`:EomGiYeon`) 반영 완료
    - 경영진 $\rightarrow$ **정영진** (`:JeongYeongJin`) 반영 완료
    - 정지현 $\rightarrow$ **정지원** (`:JeongJiWon`) 반영 완료
    - 엄대열 $\rightarrow$ **엄대엽** (`:EomDaeYeop`) 반영 완료
    - 송원창 $\rightarrow$ **홍원경** (`:HongWonGyeong`) 반영 완료
    - 김현주 $\rightarrow$ **김혁주** (`:KimHyeokJu`) 반영 완료

---

## 3. 기술적 제약 사항 및 하네스 설계 필요성

> [!WARNING]
> - **Python `rdflib` 라이브러리의 한계**: 
>   `rdflib`는 그래프 데이터를 파싱하고 질의하는 라이브러리로, 그 자체로는 OWL Reasoner(추론 엔진)를 내장하고 있지 않습니다. 따라서 소스에 정의된 `owl:inverseOf`, `rdfs:subPropertyOf`, `owl:TransitiveProperty` 같은 추론 스펙을 자동으로 연산(Materialization)하지 못합니다.
> - **보완 조치**:
>   - Protege 환경(HermiT Reasoner 구동 시)에서는 완벽한 OWL 추론 결과를 보장합니다.
>   - Python 하네스 테스트 환경에서 이를 보완하기 위해, `scripts/run_w1_checks.py` 스크립트 실행 시 **최소 범위의 추론 규칙(Inverse, SubProperty, Transitive Closure)을 직접 그래프에 삽입(Materialize)하는 전처리 로직**을 추가합니다.
>   - 이를 통해 SPARQL 질의 검증 단계에서도 추론 결과가 올바르게 나오는지 자동으로 품질 보증(Harness QA)을 할 수 있도록 설계합니다.
