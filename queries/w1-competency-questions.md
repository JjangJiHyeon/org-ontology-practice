# W1 Competency Questions (CQ) SPARQL 쿼리 가이드

본 문서는 W1 단계에서 설계된 회사 조직 온톨로지가 비즈니스 요구사항(Competency Questions)에 올바르게 답할 수 있는지 검증하기 위한 SPARQL 쿼리와 그 개념적 설명입니다.

*참고: 모든 쿼리는 기본 네임스페이스 `http://example.org/pins#`를 기준으로 동작하며, Protege의 SPARQL Query 탭이나 W2 단계의 Triple Store에서 실행 가능합니다.*

---

## CQ 1. 유지현은 어느 조직에 속해 있는가?

- **개념**: 특정 인물(`Person`) 인스턴스의 소속 조직(`OrganizationUnit`)을 조회합니다.
- **SPARQL 쿼리**:
  ```sparql
  PREFIX : <http://example.org/pins#>
  PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>

  SELECT ?org ?orgLabel WHERE {
    ?person rdfs:label "유지현"@ko .
    ?person :memberOf ?org .
    ?org rdfs:label ?orgLabel .
  }
  ```
- **추론 활용**: 유지현은 온톨로지 소스에서 `:AICoE`에 `:memberOf` 관계로 수동 지정되어 있으므로, 해당 조직이 반환됩니다.

---

## CQ 2. 온톨로지본부의 책임자는 누구인가?

- **개념**: 특정 조직의 책임자(`hasLeader`)로 지정된 인물을 검색합니다.
- **SPARQL 쿼리**:
  ```sparql
  PREFIX : <http://example.org/pins#>
  PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>

  SELECT ?leader ?leaderLabel WHERE {
    ?org rdfs:label "온톨로지본부"@ko .
    ?org :hasLeader ?leader .
    ?leader rdfs:label ?leaderLabel .
  }
  ```
- **결과**: `ChaSangMin` (차상민) 인스턴스가 반환됩니다.

---

## CQ 3. 차상민은 어떤 조직을 이끄는가?

- **개념**: 인물이 이끄는 조직(`leads`)을 질의합니다.
- **SPARQL 쿼리**:
  ```sparql
  PREFIX : <http://example.org/pins#>
  PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>

  SELECT ?org ?orgLabel WHERE {
    ?person rdfs:label "차상민"@ko .
    ?person :leads ?org .
    ?org rdfs:label ?orgLabel .
  }
  ```
- **추론 활용**: 온톨로지 소스에는 `OntologyHQ hasLeader ChaSangMin`만 정의되어 있으나, `hasLeader`와 `leads`가 **역관계(InverseOf)**로 설정되어 있으므로 추론기에 의해 차상민이 온톨로지본부를 이끈다는 사실이 자동으로 도출됩니다.

---

## CQ 4. 상무 직급자는 누구인가?

- **개념**: 특정 직급(`Position`)을 가진 임직원을 조회합니다.
- **SPARQL 쿼리**:
  ```sparql
  PREFIX : <http://example.org/pins#>
  PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>

  SELECT ?person ?personLabel WHERE {
    ?position rdfs:label "상무"@ko .
    ?person :hasPosition ?position .
    ?person rdfs:label ?personLabel .
  }
  ```
- **결과**: 이재상, 한정훈, 이수용, 차상민, 엄기연 총 5명의 인물이 반환됩니다.

---

## CQ 5. AI CoE본부 산하에는 어떤 조직이 있는가?

- **개념**: 지정된 조직의 하위 조직(`hasSubUnit`) 목록을 구합니다.
- **SPARQL 쿼리**:
  ```sparql
  PREFIX : <http://example.org/pins#>
  PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>

  SELECT ?subUnit ?subUnitLabel WHERE {
    ?parentOrg rdfs:label "AI_CoE본부"@ko .
    ?parentOrg :hasSubUnit ?subUnit .
    ?subUnit rdfs:label ?subUnitLabel .
  }
  ```
- **결과**: `AICoE` (AI_CoE), `AILab` (AI_Lab)이 반환됩니다.

---

## CQ 6. AX1본부의 구성원은 누구인가?

- **개념**: 특정 조직에 소속된 멤버(`hasMember`) 목록을 조회합니다.
- **SPARQL 쿼리**:
  ```sparql
  PREFIX : <http://example.org/pins#>
  PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>

  SELECT ?memberLabel WHERE {
    ?org rdfs:label "AX1본부"@ko .
    ?org :hasMember ?member .
    ?member rdfs:label ?memberLabel .
  }
  ```
- **추론 활용**: 
  - AX1본부의 구성원으로 등록된 9명(정영진, 장철영 등)은 `:memberOf`가 선언되어 있어 역관계 추론에 의해 `hasMember` 목록에 잡힙니다.
  - 또한, **AX1본부장인 한정훈 상무**는 소스에서 `:hasLeader` 관계로만 등록되어 있지만, `hasLeader`가 `hasMember` 웅크린 **하위 속성(subPropertyOf)**이므로, 한정훈 상무 역시 구성원 목록에 자동으로 포함되는 추론 결과를 보여줍니다.

---

## CQ 7. 조직별 표시 인원 수

본 질문은 두 가지 관점(공식 보고 기준 vs 실제 그래프 데이터 집계)에서 다룰 수 있습니다.

### 관점 A. 조직도에 명시된 공식 보고 인원수 질의 (Data Property 조회)
- **SPARQL 쿼리**:
  ```sparql
  PREFIX : <http://example.org/pins#>
  PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>

  SELECT ?hqLabel ?count WHERE {
    ?hq :subUnitOf :PineTree .
    ?hq rdfs:label ?hqLabel .
    ?hq :reportedHeadcount ?count .
  }
  ```

### 관점 B. 온톨로지에 등록된 실제 인물 집계 (Aggregate Query)
- **SPARQL 쿼리**:
  ```sparql
  PREFIX : <http://example.org/pins#>
  PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>

  SELECT ?hqLabel (COUNT(?member) AS ?actualMemberCount) WHERE {
    ?hq :subUnitOf :PineTree .
    ?hq rdfs:label ?hqLabel .
    ?hq :hasMember ?member .
  }
  GROUP BY ?hq ?hqLabel
  ```

---

## CQ 8. 특정 사람이 속한 상위 조직 경로는 무엇인가?

- **개념**: `subUnitOf` 속성의 **전이성(Transitivity)**을 활용하여 말단 부서 소속 임직원의 상위 조직 계층 구조를 모두 추적합니다.
- **SPARQL 쿼리 (예: 유지현의 상위 조직 경로)**:
  ```sparql
  PREFIX : <http://example.org/pins#>
  PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>

  SELECT ?parentOrg ?parentOrgLabel WHERE {
    ?person rdfs:label "유지현"@ko .
    ?person :memberOf ?directOrg .
    ?directOrg :subUnitOf ?parentOrg .
    ?parentOrg rdfs:label ?parentOrgLabel .
  }
  ```
- **추론 활용**:
  - 유지현의 직속 조직은 `AICoE`입니다.
  - 온톨로지 데이터 상에서 `AICoE`는 `AICoEHQ`의 하위 조직(`subUnitOf`)이고, `AICoEHQ`는 `PineTree`(파인트리)의 하위 조직입니다.
  - `subUnitOf`가 `owl:TransitiveProperty`로 지정되어 있어, 추론 후에는 `AICoE subUnitOf PineTree`가 도출됩니다.
  - 결과적으로 유지현의 직접 상위 조직인 **AI_CoE본부**뿐만 아니라 최상위 조직인 **파인트리**까지 경로상에 나타나게 됩니다.
