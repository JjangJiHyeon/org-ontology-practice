# W2 RDF & SPARQL 기술 설명서 (PineTree Ontology)

본 설명서는 W2 단계의 핵심인 RDF(Resource Description Framework) 데이터 모델과 SPARQL 쿼리 언어의 개념, 그리고 W1 온톨로지와의 맵핑 원리를 설명합니다.

---

## 1. RDF Triple 개념

### 1.1 주어-서술어-목적어 (Subject-Predicate-Object) 구조
RDF는 지식을 그래프 형태로 표현하기 위한 표준 프레임워크입니다. 지식의 최소 단위를 **트리플(Triple)**이라 부르며, 다음과 같이 3개의 요소로 구성됩니다.

$$\text{Subject (주어)} \xrightarrow{\text{Predicate (서술어)}} \text{Object (목적어)}$$

- **주어 (Subject)**: 서술의 대상이 되는 자원(Resource)으로, 고유한 URI/IRI로 표현됩니다.
- **서술어 (Predicate)**: 주어와 목적어의 관계(Relationship) 혹은 속성(Property)을 의미합니다.
- **목적어 (Object)**: 관계를 맺는 다른 자원(URI/IRI) 혹은 리터럴(Literal, 예: 문자열, 정수 등)입니다.

### 1.2 예시
- **객체 관계 (Object Property)**:
  `pins:OntologyHQ` (주어) $\xrightarrow{\text{pins:hasLeader}}$ `pins:ChaSangMin` (목적어)
  - 의미: 온톨로지본부의 본부장은 차상민이다.
- **데이터 속성 (Data Property)**:
  `pins:OntologyHQ` (주어) $\xrightarrow{\text{pins:reportedHeadcount}}$ `"9"^^xsd:integer` (목적어)
  - 의미: 온톨로지본부의 공식 인원 수는 9명이다.

---

## 2. W1 온톨로지의 RDF Triple 표현

W1에서 작성한 Turtle(`.ttl`) 포맷은 RDF 트리플을 텍스트로 축약하여 표현하는 표준 문법입니다.
예를 들어, 아래의 Turtle 코드는:
```turtle
:OntologyHQ rdf:type :Headquarters ;
            rdfs:label "온톨로지본부"@ko ;
            :hasLeader :ChaSangMin ;
            :reportedHeadcount 9 .
```
해석기(Parser)에 의해 다음과 같이 4개의 독립된 RDF 트리플로 분해됩니다:
1. `(http://example.org/pins#OntologyHQ, http://www.w3.org/1999/02/22-rdf-syntax-ns#type, http://example.org/pins#Headquarters)`
2. `(http://example.org/pins#OntologyHQ, http://www.w3.org/2000/01/rdf-schema#label, "온톨로지본부"@ko)`
3. `(http://example.org/pins#OntologyHQ, http://example.org/pins#hasLeader, http://example.org/pins#ChaSangMin)`
4. `(http://example.org/pins#OntologyHQ, http://example.org/pins#reportedHeadcount, 9)`

---

## 3. SPARQL 언어와 CQ 해결

### 3.1 SPARQL 개요
**SPARQL (SPARQL Protocol and RDF Query Language)**은 RDF 그래프 데이터를 질의하기 위한 W3C 표준 쿼리 언어입니다. SQL과 유사하게 `SELECT`, `WHERE` 절을 사용하지만, 테이블이 아닌 **그래프 패턴 매칭(Graph Pattern Matching)** 방식으로 동작합니다.

### 3.2 8대 CQ(Competency Questions) 해결 명세

W2에서 작성된 개별 SPARQL 쿼리 파일([queries/w2/](file:///c:/Users/jihyeon/Desktop/ontology%20test/org-ontology-practice/queries/w2/))의 동작 원리는 다음과 같습니다.

1. **CQ1 (유지현의 소속 조직 조회)**: `cq1_member_of.rq`
   - 유지현(`rdfs:label "유지현"@ko`)인 개체가 `:memberOf`로 지목하는 조직 IRI와 한글 명칭을 맵핑하여 추출합니다.
2. **CQ2 (온톨로지본부 책임자 조회)**: `cq2_ontology_leader.rq`
   - 온톨로지본부(`rdfs:label "온톨로지본부"@ko`) 개체의 `:hasLeader` 관계를 추적하여 인물 ID와 실명을 도출합니다.
3. **CQ3 (차상민 리더십 조회)**: `cq3_leads_by_person.rq`
   - 차상민이 `:leads`하는 조직을 역관계 추론을 거친 그래프 상에서 조회합니다.
4. **CQ4 (상무 직급자 조회)**: `cq4_executive_directors.rq`
   - 직급 클래스의 한글명이 `"상무"`인 개체를 `:hasPosition`으로 갖는 모든 임직원을 매칭합니다.
5. **CQ5 (AI CoE본부 산하 조직 조회)**: `cq5_ai_coe_sub_units.rq`
   - `AI_CoE본부` 개체가 `:hasSubUnit`으로 갖는 하위 조직 목록(`AI_CoE`, `AI_Lab`)을 조회합니다.
6. **CQ6 (AX1본부 구성원 조회)**: `cq6_ax1_members.rq`
   - `AX1본부`가 `:hasMember` 관계를 갖는 모든 인원을 추출합니다. SubProperty 추론에 의해 AX1본부장인 한정훈 상무도 정상 조회됩니다.
7. **CQ7 (조직별 표시 인원 수 조회)**: `cq7_reported_headcount.rq`
   - `:reportedHeadcount` 속성을 가진 모든 조직 단위(`OrganizationUnit`)와 그 설정값을 정수(xsd:integer)로 형변환하여 맵핑합니다.
8. **CQ8 (상위 조직 목록 조회)**: `cq8_org_path.rq`
   - 유지현이 소속된 조직(`direct_org`)으로부터 상위 조직 계층을 따라 연결된 모든 상위 조직 목록을 `subUnitOf` 관계 추론 그래프 기반으로 질의합니다.

---

## 4. 명시 트리플 vs 추론 트리플의 차이

품질 보증 관문(Gate)을 충족하기 위해서는 다음 두 트리플 종류의 명확한 차이를 구분해 검증해야 합니다.

- **명시 트리플 (Explicit Triples)**:
  - 개발자가 `org-2026.ttl` 파일에 텍스트 형태로 직접 선언하여 기록한 트리플들입니다.
  - 예: `:OntologyHQ :hasLeader :ChaSangMin .`
- **추론 트리플 (Inferred Triples)**:
  - 온톨로지에 정의된 시맨틱 규칙(역관계, 하위속성, 이행성 등)에 근거하여 추론 엔진이 자동으로 연역해 낸 암시적 사실입니다.
  - 예: `:ChaSangMin :leads :OntologyHQ .` (InverseOf 추론 결과)
  - 예: `:AX1HQ :hasMember :HanJungHoon .` (hasLeader $\sqsubseteq$ hasMember 추론 결과)

---

## 5. Python `rdflib` 추론 한계 및 보완 (Materialization)

- **한계**: Python의 기본 `rdflib` 라이브러리는 RDF 그래프의 파싱 및 SPARQL 엔진 역할만 수행하므로, OWL 스펙에 정의된 관계성(Inverse, Transitive 등)을 자동으로 생성하지 못합니다.
- **보완**: W2의 자동화 테스트 하네스(`scripts/run_w2_sparql.py`)에서는 W1의 검증 규칙을 유지하기 위해 공통 모듈인 [reasoning_utils.py](file:///c:/Users/jihyeon/Desktop/ontology%20test/org-ontology-practice/scripts/reasoning_utils.py)의 `materialize_reasoning` 전처리 연산을 수행하여 메모리 그래프에 추론 트리플을 직접 주입한 뒤 질의를 검증합니다.

---

## 6. W3 Neo4j/Cypher 전환 예고

W3 단계에서는 RDF Triple 구조가 LPG(Labeled Property Graph) 형태인 **Node(노드)**와 **Relationship(관계)** 구조로 이관될 예정입니다.

- **노드 전환**: RDF 주어/목적어 자원은 속성(Property)을 갖는 노드로 매핑됩니다.
  - 예: `:ChaSangMin` $\rightarrow$ `(:Person {id: 'ChaSangMin', name: '차상민'})`
- **관계 전환**: 객체 속성(Object Property)은 방향성이 지정된 Neo4j 엣지로 매핑됩니다.
  - 예: `leads` $\rightarrow$ `[:LEADS]` 관계
- **Cypher 탐색**: SPARQL의 transitive path 질의는 Cypher의 가변 길이 패턴 조회를 통해 더욱 직관적이고 고성능으로 표현될 것입니다.
  - 예: `(direct)-[:SUB_UNIT_OF*]->(parent)`

---

## 7. Git 브랜치 운용 규칙

프로젝트의 안정적인 코드 형상 관리를 위해 다음과 같은 브랜치 전략을 준수합니다.

- **브랜치 명명 규칙**:
  - 새로운 실습 기능 개발 및 검증 하네스 추가 시에는 반드시 **`feature/`** 접두사를 사용해야 합니다.
  - 예시: 현재 W2 구현을 위해 생성된 활성화 브랜치는 **`feature/w2-rdf-sparql`** 입니다.
- **Merge 원칙**:
  - 브랜치 동결(Freeze) 검증이 모두 통과하기 전까지는 상위 브랜치(e.g., `main`)로 병합되지 않아야 합니다.
