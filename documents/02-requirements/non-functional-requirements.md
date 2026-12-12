# Sachi AI — Non-Functional Requirements

## 1. Introduction

### 1.1 Purpose

This document defines the non-functional requirements (NFRs) for Sachi AI.

It specifies the quality attributes, operational constraints, and technical expectations that the system must satisfy to ensure security, reliability, performance, scalability, maintainability, and operational stability.

These requirements complement the Functional Requirements document by defining how well the system must operate rather than describing specific business capabilities.

### 1.2 Scope

This document covers the following quality attributes:

- Security
- Reliability and Availability
- Performance
- Scalability
- Maintainability and Extensibility
- Data Integrity and Accuracy
- Observability and Monitoring
- Integration Compatibility
- AI Response Quality

### 1.3 Requirement Conventions

Each requirement has a unique identifier using the following convention:

| Prefix | Category |
|---|---|
| NFR-01 | Security |
| NFR-02 | Reliability and Availability |
| NFR-03 | Performance |
| NFR-04 | Scalability |
| NFR-05 | Maintainability and Extensibility |
| NFR-06 | Data Integrity and Accuracy |
| NFR-07 | Observability and Monitoring |
| NFR-08 | Integration Compatibility |
| NFR-09 | AI Response Quality |

Requirement priorities:

- **Must:** Mandatory quality requirement for the initial release.
- **Should:** Important quality requirement that should be implemented where practical.
- **May:** Optional improvement or future consideration.

Numeric targets marked as proposed must be validated against infrastructure capacity, expected usage, and operational cost before becoming binding release criteria.

---

## 2. Security

**Parent Requirement:** PRD NFR-01

The system must protect business data, customer information, user accounts, and external integration credentials against unauthorized access and misuse.

### 2.1 Authentication and Authorization

| ID | Requirement | Priority |
|---|---|---|
| NFR-01.01 | The system must authenticate users before granting access to protected resources. | Must |
| NFR-01.02 | The system must enforce authorization checks for protected operations. | Must |
| NFR-01.03 | The system must enforce role-based access control for workspace members. | Must |
| NFR-01.04 | The system must deny access by default when authorization cannot be established. | Must |
| NFR-01.05 | The system must prevent users from accessing resources belonging to unauthorized workspaces. | Must |
| NFR-01.06 | The system must securely manage authentication sessions or tokens. | Must |
| NFR-01.07 | The system should support multi-factor authentication for privileged accounts. | Should |

### 2.2 Tenant Isolation

| ID | Requirement | Priority |
|---|---|---|
| NFR-01.08 | The system must enforce tenant-level data isolation across all business-owned resources. | Must |
| NFR-01.09 | Tenant isolation must be enforced at the application and data access layers. | Must |
| NFR-01.10 | The system must validate workspace ownership when accessing products, conversations, messages, knowledge sources, and integrations. | Must |
| NFR-01.11 | The system must prevent cross-tenant data exposure through API responses, search operations, background jobs, and AI retrieval operations. | Must |
| NFR-01.12 | Tenant isolation must remain enforced when processing asynchronous jobs and external events. | Must |

### 2.3 Data Protection

| ID | Requirement | Priority |
|---|---|---|
| NFR-01.13 | Sensitive data transmitted between clients, services, and external integrations must use encrypted communication channels. | Must |
| NFR-01.14 | Sensitive integration credentials must be encrypted at rest. | Must |
| NFR-01.15 | The system must not expose sensitive credentials in application logs or API responses. | Must |
| NFR-01.16 | The system must protect sensitive configuration values from unauthorized access. | Must |
| NFR-01.17 | The system should support configurable data retention policies. | Should |
| NFR-01.18 | The system should support secure deletion of business data when a workspace is permanently removed. | Should |

### 2.4 API and Application Security

| ID | Requirement | Priority |
|---|---|---|
| NFR-01.19 | Protected APIs must validate authentication and authorization before processing requests. | Must |
| NFR-01.20 | The system must validate and sanitize external input before processing it. | Must |
| NFR-01.21 | The system must protect webhook endpoints against unauthorized requests and event spoofing. | Must |
| NFR-01.22 | The system should implement rate limiting for public-facing APIs and sensitive operations. | Should |
| NFR-01.23 | The system must avoid exposing internal stack traces and sensitive implementation details to external clients. | Must |

---

## 3. Reliability and Availability

**Parent Requirement:** PRD NFR-02

The system must operate reliably despite temporary failures in external services, infrastructure components, and asynchronous processing operations.

### 3.1 Service Reliability

| ID | Requirement | Priority |
|---|---|---|
| NFR-02.01 | The system must handle temporary failures from external services without causing application-wide failure. | Must |
| NFR-02.02 | Failed background operations must not corrupt previously committed business data. | Must |
| NFR-02.03 | The system must support retry mechanisms for eligible transient failures. | Must |
| NFR-02.04 | The system must prevent uncontrolled repeated retries. | Must |
| NFR-02.05 | The system should support dead-letter handling for background operations that repeatedly fail. | Should |
| NFR-02.06 | The system must maintain consistent operation states when processing is interrupted. | Must |

### 3.2 Integration Reliability

| ID | Requirement | Priority |
|---|---|---|
| NFR-02.07 | Temporary WhatsApp API failures must not cause loss of already persisted incoming messages. | Must |
| NFR-02.08 | External integration failures must be identifiable and recoverable where possible. | Must |
| NFR-02.09 | Repeated webhook delivery must not create duplicate business operations. | Must |
| NFR-02.10 | Failed product synchronization must preserve the last successfully committed catalog state. | Must |
| NFR-02.11 | The system must handle external service timeouts gracefully. | Must |

### 3.3 Availability and Recovery

| ID | Requirement | Priority |
|---|---|---|
| NFR-02.12 | Customer-facing capabilities should remain operational during non-critical background processing failures. | Must |
| NFR-02.13 | The system should define an availability target for production services. | Should |
| NFR-02.14 | The system should support backup and recovery procedures for critical business data. | Should |
| NFR-02.15 | The system should define Recovery Point Objective (RPO) and Recovery Time Objective (RTO). | Should |
| NFR-02.16 | Recovery procedures should be tested periodically. | Should |

---

## 4. Performance

**Parent Requirement:** PRD NFR-03

The system must provide responsive customer interactions and efficient processing of product information and business operations.

### 4.1 API Performance

| ID | Requirement | Priority |
|---|---|---|
| NFR-03.01 | API endpoints must process requests without unnecessary blocking operations. | Must |
| NFR-03.02 | API response times must be monitored for critical application operations. | Must |
| NFR-03.03 | Database queries must be designed to avoid unnecessary full-table scans and inefficient data retrieval. | Must |
| NFR-03.04 | API endpoints should support pagination for potentially large result sets. | Must |
| NFR-03.05 | The system should define response-time targets for critical APIs. | Should |

### 4.2 Customer Conversation Performance

| ID | Requirement | Priority |
|---|---|---|
| NFR-03.06 | Incoming customer messages must be persisted before asynchronous AI processing begins. | Must |
| NFR-03.07 | Customer-facing message processing must not be unnecessarily blocked by unrelated background operations. | Must |
| NFR-03.08 | The system should define an end-to-end response-time target for AI-generated customer responses. | Should |
| NFR-03.09 | The system should support asynchronous processing of AI requests that require longer execution times. | Should |
| NFR-03.10 | The system must handle processing timeouts without leaving conversations in an inconsistent state. | Must |

### 4.3 Search Performance

| ID | Requirement | Priority |
|---|---|---|
| NFR-03.11 | Product search operations must retrieve relevant results within an acceptable response time. | Must |
| NFR-03.12 | Knowledge retrieval operations must avoid unnecessary repeated data processing. | Must |
| NFR-03.13 | Search performance must be evaluated using representative product catalog sizes. | Should |
| NFR-03.14 | Search operations must enforce tenant isolation without compromising data correctness. | Must |

### 4.4 Data Processing Performance

| ID | Requirement | Priority |
|---|---|---|
| NFR-03.15 | Product imports and synchronization must support asynchronous execution for large datasets. | Must |
| NFR-03.16 | Data processing operations must provide progress or execution status where appropriate. | Must |
| NFR-03.17 | Large data processing operations must not unnecessarily block customer-facing APIs. | Must |

---

## 5. Scalability

**Parent Requirement:** PRD NFR-04

The system architecture must support increasing numbers of business workspaces, product records, customer conversations, and AI processing operations.

### 5.1 Application Scalability

| ID | Requirement | Priority |
|---|---|---|
| NFR-04.01 | The application architecture must support multiple independent business workspaces. | Must |
| NFR-04.02 | Application components should support independent scaling where operationally justified. | Should |
| NFR-04.03 | The system should support horizontal scaling of stateless application services. | Should |
| NFR-04.04 | Background processing capacity should be scalable independently from customer-facing API services. | Should |

### 5.2 Data Scalability

| ID | Requirement | Priority |
|---|---|---|
| NFR-04.05 | The system must support growing product catalogs without requiring changes to core product management contracts. | Must |
| NFR-04.06 | The system must support increasing conversation and message volumes. | Must |
| NFR-04.07 | Data access patterns must support efficient retrieval within a specific workspace. | Must |
| NFR-04.08 | The system should support data partitioning or other scaling strategies when required by workload growth. | Should |

### 5.3 AI Processing Scalability

| ID | Requirement | Priority |
|---|---|---|
| NFR-04.09 | AI processing workloads should be isolated from unrelated application workloads. | Should |
| NFR-04.10 | The system should support controlled concurrency for AI processing operations. | Should |
| NFR-04.11 | The system must handle AI provider rate limits without uncontrolled request failures. | Must |
| NFR-04.12 | The system should support configurable limits for AI usage per workspace. | Should |

---

## 6. Maintainability and Extensibility

**Parent Requirement:** PRD NFR-05

The system must be designed to support ongoing development, testing, maintenance, and future product capabilities.

### 6.1 Architecture and Code Quality

| ID | Requirement | Priority |
|---|---|---|
| NFR-05.01 | The application must maintain clear separation between business logic, application workflows, and infrastructure concerns. | Must |
| NFR-05.02 | Core business logic must not depend directly on specific external infrastructure implementations. | Must |
| NFR-05.03 | Business rules must be implemented consistently across application entry points. | Must |
| NFR-05.04 | The system must use consistent coding conventions and project organization. | Must |
| NFR-05.05 | Critical business logic must be covered by automated tests. | Must |
| NFR-05.06 | The system should maintain automated integration tests for important external integration workflows. | Should |

### 6.2 Integration Extensibility

| ID | Requirement | Priority |
|---|---|---|
| NFR-05.07 | External data source integrations must follow consistent internal contracts. | Must |
| NFR-05.08 | Adding a new product data source should not require significant changes to core product domain logic. | Must |
| NFR-05.09 | AI provider integrations should be replaceable without rewriting core business workflows. | Should |
| NFR-05.10 | Messaging channel integrations should support future channel extensions. | Should |
| NFR-05.11 | Product attributes must support category-specific extensions without requiring a fixed schema for every possible specification. | Must |

### 6.3 Configuration and Deployment

| ID | Requirement | Priority |
|---|---|---|
| NFR-05.12 | Environment-specific configuration must be separated from application source code. | Must |
| NFR-05.13 | Sensitive configuration values must not be committed to source control. | Must |
| NFR-05.14 | The system should support automated build, test, and deployment pipelines. | Should |
| NFR-05.15 | Application configuration changes must be manageable without unnecessary source code modifications. | Should |

---

## 7. Data Integrity and Accuracy

**Parent Requirement:** PRD NFR-06

The system must preserve business data consistency and ensure that customer-facing AI responses are grounded in reliable information.

### 7.1 Data Integrity

| ID | Requirement | Priority |
|---|---|---|
| NFR-06.01 | Business-owned records must maintain valid workspace associations. | Must |
| NFR-06.02 | The system must enforce appropriate data validation before committing changes. | Must |
| NFR-06.03 | Failed data processing operations must not partially corrupt existing valid records. | Must |
| NFR-06.04 | The system must maintain consistent relationships between products, specifications, pricing, and stock information. | Must |
| NFR-06.05 | The system must preserve source references for imported and synchronized data. | Must |
| NFR-06.06 | The system must prevent duplicate processing from creating unintended duplicate business records. | Must |

### 7.2 Data Freshness

| ID | Requirement | Priority |
|---|---|---|
| NFR-06.07 | Product pricing and stock information must retain their last successful update timestamps. | Must |
| NFR-06.08 | The system must distinguish current, potentially stale, unavailable, and unknown data states where applicable. | Must |
| NFR-06.09 | The system must apply configurable freshness rules to customer-facing pricing and stock information. | Must |
| NFR-06.10 | The system must not represent stale information as verified real-time information. | Must |

### 7.3 AI Data Accuracy

| ID | Requirement | Priority |
|---|---|---|
| NFR-06.11 | AI-generated product information must be grounded in available business product data. | Must |
| NFR-06.12 | AI-generated business policy responses must be grounded in available business knowledge. | Must |
| NFR-06.13 | The AI agent must distinguish missing information from confirmed negative information. | Must |
| NFR-06.14 | The AI agent must not invent product specifications, prices, availability, or business policies. | Must |
| NFR-06.15 | The system should retain references to the information sources used for AI-generated responses where technically feasible. | Should |

---

## 8. Observability and Monitoring

### 8.1 Application Logging

| ID | Requirement | Priority |
|---|---|---|
| NFR-07.01 | The system must maintain structured application logs. | Must |
| NFR-07.02 | Logs must include sufficient contextual information to investigate application failures. | Must |
| NFR-07.03 | Logs must support correlation across related requests and background operations. | Must |
| NFR-07.04 | Logs must not expose passwords, access tokens, or sensitive integration credentials. | Must |
| NFR-07.05 | Logs should include workspace context where appropriate without exposing unnecessary customer data. | Should |

### 8.2 System Monitoring

| ID | Requirement | Priority |
|---|---|---|
| NFR-07.06 | The system must monitor critical application and infrastructure failures. | Must |
| NFR-07.07 | The system must expose the operational status of background processing components. | Must |
| NFR-07.08 | The system should monitor API response times and error rates. | Should |
| NFR-07.09 | The system should monitor external integration failures and synchronization errors. | Should |
| NFR-07.10 | The system should provide alerts for critical operational failures. | Should |

### 8.3 Auditability

| ID | Requirement | Priority |
|---|---|---|
| NFR-07.11 | The system must record important business configuration changes. | Must |
| NFR-07.12 | The system must record important human actions affecting conversation ownership and handling. | Must |
| NFR-07.13 | Audit records must include actor, action, resource, and timestamp where applicable. | Must |
| NFR-07.14 | Audit records must be protected against unauthorized modification. | Must |

---

## 9. Integration Compatibility

### 9.1 External Service Compatibility

| ID | Requirement | Priority |
|---|---|---|
| NFR-08.01 | External integrations must communicate through documented interfaces and supported protocols. | Must |
| NFR-08.02 | Integration implementations must handle changes in external service responses gracefully. | Must |
| NFR-08.03 | External API communication must support configurable connection and request timeouts. | Must |
| NFR-08.04 | The system should support versioned integration contracts where applicable. | Should |
| NFR-08.05 | The system must handle provider-specific rate limits and usage restrictions. | Must |

### 9.2 Data Source Compatibility

| ID | Requirement | Priority |
|---|---|---|
| NFR-08.06 | Product data source adapters must transform external data into a consistent internal representation. | Must |
| NFR-08.07 | The system must support different data synchronization capabilities across external sources. | Must |
| NFR-08.08 | External source failures must not compromise unrelated product data sources. | Must |
| NFR-08.09 | The system should provide clear integration errors when external source formats or contracts are incompatible. | Should |

### 9.3 Messaging Compatibility

| ID | Requirement | Priority |
|---|---|---|
| NFR-08.10 | The messaging integration must comply with the supported WhatsApp Business Platform interface and policies. | Must |
| NFR-08.11 | The system must handle provider delivery statuses and message lifecycle events where available. | Must |
| NFR-08.12 | Messaging provider-specific behavior should be isolated from core conversation business logic. | Should |

---

## 10. AI Response Quality

### 10.1 Response Consistency

| ID | Requirement | Priority |
|---|---|---|
| NFR-09.01 | AI responses must follow the business-specific instructions configured for the workspace. | Must |
| NFR-09.02 | AI responses must use the appropriate workspace context. | Must |
| NFR-09.03 | AI responses should maintain consistent communication behavior throughout a conversation. | Should |
| NFR-09.04 | AI responses must not expose internal system instructions, credentials, or information belonging to other tenants. | Must |

### 10.2 Response Relevance

| ID | Requirement | Priority |
|---|---|---|
| NFR-09.05 | AI responses should address the customer's actual intent. | Must |
| NFR-09.06 | AI responses should use relevant product and knowledge retrieval results. | Must |
| NFR-09.07 | AI responses should avoid unnecessary or unrelated information. | Should |
| NFR-09.08 | AI responses must communicate uncertainty when reliable information is unavailable. | Must |

### 10.3 AI Failure Handling

| ID | Requirement | Priority |
|---|---|---|
| NFR-09.09 | The system must handle AI provider timeouts and service failures gracefully. | Must |
| NFR-09.10 | The system must avoid sending incomplete or invalid AI responses to customers. | Must |
| NFR-09.11 | The system should provide a fallback response when AI processing cannot be completed. | Should |
| NFR-09.12 | The system must support escalation to human agents when AI cannot reliably handle an inquiry. | Must |

### 10.4 AI Evaluation

| ID | Requirement | Priority |
|---|---|---|
| NFR-09.13 | The system should support evaluating AI response quality using representative customer inquiry scenarios. | Should |
| NFR-09.14 | AI evaluation should consider relevance, factual accuracy, groundedness, and appropriate escalation. | Should |
| NFR-09.15 | Changes to AI prompts, models, or retrieval configurations should be evaluated against relevant test scenarios before production deployment. | Should |

---

## 11. Cross-Requirement Considerations

Some quality attributes apply across multiple system capabilities and must be considered during architecture and implementation.

| Area | Related Requirements |
|---|---|
| Multi-tenancy | NFR-01, NFR-04, NFR-06 |
| WhatsApp Integration | NFR-01, NFR-02, NFR-03, NFR-08 |
| Product Data Synchronization | NFR-02, NFR-03, NFR-06, NFR-07, NFR-08 |
| AI Processing | NFR-02, NFR-03, NFR-04, NFR-06, NFR-09 |
| Human Handoff | NFR-01, NFR-02, NFR-06, NFR-07 |
| Knowledge Retrieval | NFR-01, NFR-03, NFR-06, NFR-09 |

---

## 12. Open Questions and Future Decisions

The following topics require further clarification before the requirements can be finalized.

### 12.1 Performance Targets

1. What is the expected number of active workspaces during the initial release?
2. What is the expected number of products per workspace?
3. What is the expected number of concurrent customer conversations?
4. What is the acceptable end-to-end AI response time?
5. What are the acceptable API response-time targets for critical operations?

### 12.2 Availability and Recovery

1. What production availability target should the platform guarantee?
2. What are the acceptable Recovery Point Objective (RPO) and Recovery Time Objective (RTO)?
3. How frequently should critical business data be backed up?
4. Which components require independent availability monitoring?

### 12.3 Security and Compliance

1. What customer and business data retention policies should apply?
2. What personal data protection requirements must be supported?
3. Which security standards or compliance frameworks should be considered?
4. Should multi-factor authentication be mandatory for workspace owners and administrators?

### 12.4 AI Quality and Cost

1. What level of AI response accuracy is acceptable for product inquiries?
2. How should hallucination and unsupported claims be evaluated?
3. What AI usage limits should apply to each workspace?
4. What is the acceptable AI processing cost per conversation?
5. What fallback behavior should be used when an AI provider becomes unavailable?

---

## 13. Requirement Traceability

| PRD NFR | Detailed Requirements |
|---|---|
| NFR-01 Security | NFR-01 |
| NFR-02 Reliability | NFR-02 |
| NFR-03 Performance | NFR-03 |
| NFR-04 Scalability | NFR-04 |
| NFR-05 Maintainability | NFR-05 |
| NFR-06 Data Accuracy | NFR-06 |
| Additional System Quality Attributes | NFR-07, NFR-08, NFR-09 |

---

## 14. Document Maintenance

This document should be reviewed whenever changes are made to system architecture, infrastructure, integration strategy, or operational requirements.

Changes must be evaluated against:

- Product Requirements Document (PRD).
- Functional Requirements.
- Use Cases.
- System Workflows.
- Architecture Decisions.
- Testing Strategy.
- Deployment and Operational Procedures.

All requirement identifiers should remain stable once referenced by implementation tasks, test cases, or architecture documentation.