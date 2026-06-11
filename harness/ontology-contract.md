# 회사 조직 온톨로지 스키마 계약서 (Ontology Contract)

본 계약서는 W1~W5 프로젝트 전체 단계에서 반드시 준수하고 유지해야 하는 회사 조직 온톨로지의 핵심 스키마와 규칙을 정의합니다. 향후 단계(W2 SPARQL, W3 Neo4j, W4 GraphRAG, W5 PoC)로 확장될 때 이 계약서에 명시된 규칙과 스키마는 임의로 수정되거나 삭제되어서는 안 됩니다.

---

## 1. 네임스페이스 및 기본 메타데이터
- **네임스페이스(Namespace)**: `http://example.org/pins#`
- **기본 접두어(Prefix)**: `:`로 표현하며, 모든 개체 식별자는 이 네임스페이스를 기본값으로 갖습니다.
- **최상위 온톨로지 URI**: `http://example.org/pins`

---

## 2. 필수 클래스 계약 (Classes)

아래 8개 클래스는 시스템의 핵심 엔티티 분류 체계이며, 계층 구조가 유지되어야 합니다.

| 클래스 ID | 설명 | 상위 클래스 |
| :--- | :--- | :--- |
| `Person` | 회사에 소속된 모든 임직원 개체 | `owl:Thing` |
| `Position` | 임직원이 부여받는 직급 체계 (대표, 상무 등) | `owl:Thing` |
| `OrganizationUnit` | 회사 내 모든 조직 단위의 최상위 클래스 | `owl:Thing` |
| `Company` | 최상위 회사 개체를 위한 클래스 | `OrganizationUnit` |
| `Headquarters` | 본부 수준의 조직 단위를 위한 클래스 | `OrganizationUnit` |
| `Division` | 부서 수준의 조직 단위를 위한 클래스 | `OrganizationUnit` |
| `Center` | 센터 수준의 조직 단위를 위한 클래스 | `OrganizationUnit` |
| `Lab` | 연구소 수준의 조직 단위를 위한 클래스 | `OrganizationUnit` |

---

## 3. 필수 객체 속성 계약 (Object Properties)

객체 속성은 개체 간의 그래프 관계 선언 및 추론의 핵심입니다. 도메인과 범위를 준수해야 합니다.

| 속성 ID | 도메인 (Domain) | 범위 (Range) | 추론 관계 스펙 (Inference) |
| :--- | :--- | :--- | :--- |
| `hasLeader` | `OrganizationUnit` | `Person` | `owl:inverseOf :leads`<br>`rdfs:subPropertyOf :hasMember` |
| `leads` | `Person` | `OrganizationUnit` | `owl:inverseOf :hasLeader` |
| `hasMember` | `OrganizationUnit` | `Person` | `owl:inverseOf :memberOf` |
| `memberOf` | `Person` | `OrganizationUnit` | `owl:inverseOf :hasMember` |
| `hasSubUnit` | `OrganizationUnit` | `OrganizationUnit` | `owl:inverseOf :subUnitOf`<br>`rdf:type owl:TransitiveProperty` |
| `subUnitOf` | `OrganizationUnit` | `OrganizationUnit` | `owl:inverseOf :hasSubUnit`<br>`rdf:type owl:TransitiveProperty` |
| `hasPosition` | `Person` | `Position` | 단방향 직급 매핑 |

---

## 4. 필수 데이터 속성 계약 (Data Properties)

리터럴 정보를 저장하기 위한 스펙입니다.

| 속성 ID | 도메인 (Domain) | 범위 (Range) | 설명 |
| :--- | :--- | :--- | :--- |
| `displayName` | 생략 (owl:Thing 가능) | `xsd:string` | 시스템 UI 및 다국어 뷰어용 기본 표시 이름 |
| `reportedHeadcount` | `OrganizationUnit` | `xsd:integer` | 조직도 이미지에 표기된 해당 조직의 공식 인원수 |
| `year` | 생략 (owl:Thing 가능) | `xsd:integer` | 조직 구조의 개편 기준 연도 (예: 2026) |

---

## 5. 변경 불가능한 추론 계약 규칙
1. **역관계 계약**: `hasLeader-leads`, `hasMember-memberOf`, `hasSubUnit-subUnitOf` 관계는 항상 상호 역관계가 작동해야 합니다. 한쪽 방향만 명시되어도 반대 관계가 연역적으로 유도되어야 합니다.
2. **소속 자동 유도**: `X hasLeader Y`가 정의되면 `X hasMember Y`가 항상 성립해야 합니다.
3. **계층 전이 계약**: `subUnitOf` 및 `hasSubUnit` 속성은 전이성(Transitivity)을 가져야 하며, 임의의 $A, B, C$ 조직에 대해 `A subUnitOf B` 이고 `B subUnitOf C` 이면 `A subUnitOf C`가 성립해야 합니다.
