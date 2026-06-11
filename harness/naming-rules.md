# 회사 조직 온톨로지 명명 규칙 정의서 (Naming Rules)

본 명명 규칙 정의서는 온톨로지 개체(Class, Property, Individual)의 고유 식별자(IRI/URI) 및 레이블 지정에 관한 명명 표준을 다룹니다. 이 표준은 W2 RDF/SPARQL 및 W3 Neo4j/Cypher 변환 시 호환성을 보장하고 데이터 모델의 안정성을 유지하기 위함입니다.

---

## 1. 개체 식별자(ID) 명명 규칙

- **원칙**: 모든 개체의 고유 식별자(로컬 IRI/URI)는 영문 ASCII 문자로만 구성된 안정 ID를 사용해야 합니다.
- **포맷 규칙**:
  - **클래스 (Classes)**: 파스칼 케이스(PascalCase)를 적용합니다.
    - 예시: `:OrganizationUnit`, `:Headquarters`, `:Person`, `:Position`
  - **속성 (Properties)**: 카멜 케이스(camelCase)를 적용합니다.
    - 예시: `:hasLeader`, `:memberOf`, `:reportedHeadcount`
  - **인물 인스턴스 (Person Individuals)**: 해당 인물의 영문 이름을 파스칼 케이스(PascalCase)로 표기합니다.
    - 예시: `:ChaSangMin`, `:EomGiYeon`, `:ChoiHeeBok`
  - **조직 인스턴스 (Organization Unit Individuals)**: 해당 조직 명칭을 영문 파스칼 케이스(PascalCase)로 축약 또는 완칭 표기합니다. 접미사로 `HQ`, `Dept`, `Team` 등을 명확히 붙여 직급/인물 ID와 혼동을 피합니다.
    - 예시: `:OntologyHQ`, `:ManagementSupportHQ`, `:AICoE`, `:AILab`
  - **직급 인스턴스 (Position Individuals)**: 직무명 영문 약어 또는 파스칼 케이스(PascalCase)를 사용합니다.
    - 예시: `:CEO`, `:ManagingDirector`, `:Member`

---

## 2. 레이블(Label) 및 표시 명칭 규칙

- **원칙**: 다국어(특히 한국어) 및 사람 가독성(Human-readable)을 위한 텍스트 표현은 레이블 속성을 통해 관리합니다. IRI에 한글 문자를 직접 사용하지 않습니다.
- **규정**:
  - **`rdfs:label`**: 실제 한글 명칭은 언어 태그 `@ko`를 명시하여 삽입합니다.
    - 예시: `:ChaSangMin rdfs:label "차상민"@ko .`
  - **`:displayName`**: 데이터 속성을 활용해 UI 표시 전용 문자열 값을 추가로 관리합니다.
    - 예시: `:OntologyHQ :displayName "온톨로지본부" .`

---

## 3. Neo4j (W3) 변환 시 ID/Name 매핑 규칙

W3 단계에서 온톨로지(RDF) 지식 그래프를 Neo4j Labeled Property Graph(LPG) 모델로 변환할 때, 식별자와 노드 속성 간의 변환 정책은 다음과 같이 고정합니다.

### 3.1 노드 및 관계 변환 맵핑
1. **온톨로지 인스턴스 ID $\rightarrow$ Neo4j 노드 속성 `id`**:
   - URI의 Local Name(샵`#` 뒤의 명칭)을 추출하여 Neo4j 노드의 `id` 속성(문자열)으로 매핑합니다.
   - 예시: `:ChaSangMin` $\rightarrow$ `(n:Person {id: 'ChaSangMin'})`
2. **`rdfs:label` 혹은 `displayName` $\rightarrow$ Neo4j 노드 속성 `name`**:
   - 한국어 레이블이나 표시 이름을 Neo4j의 `name` 속성에 문자열로 저장합니다.
   - 예시: `:ChaSangMin rdfs:label "차상민"@ko` $\rightarrow$ `(n:Person {name: '차상민'})`
3. **온톨로지 클래스 $\rightarrow$ Neo4j 노드 레이블 (Label)**:
   - 인스턴스가 속한 RDF 클래스를 Neo4j의 Label로 매핑합니다. (대문자 카멜케이스 유지)
   - 예시: `a :Headquarters` $\rightarrow$ `(n:Headquarters)`
4. **객체 속성 (Object Properties) $\rightarrow$ Neo4j 관계 (Relationships)**:
   - RDF의 객체 속성을 Neo4j 관계 타입(대문자 및 언더바 기법, UPPER_SNAKE_CASE)으로 변환합니다.
   - 역관계 쌍 중에서 주가 되는 관계를 방향성 있는 엣지로 매핑하고, 필요에 따라 역방향 조회 성능을 위해 둘 다 생성하거나 단방향만 생성하고 Cypher 조회 시 방향을 무시합니다.
   - **관계 매핑 명세**:
     - `hasLeader` $\rightarrow$ `[:HAS_LEADER]`
     - `leads` $\rightarrow$ `[:LEADS]`
     - `hasMember` $\rightarrow$ `[:HAS_MEMBER]`
     - `memberOf` $\rightarrow$ `[:MEMBER_OF]`
     - `hasSubUnit` $\rightarrow$ `[:HAS_SUB_UNIT]`
     - `subUnitOf` $\rightarrow$ `[:SUB_UNIT_OF]`
     - `hasPosition` $\rightarrow$ `[:HAS_POSITION]`
