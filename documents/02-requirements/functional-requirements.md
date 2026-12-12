# Sachi AI — Functional Requirements

## 1. Introduction

### 1.1 Purpose

This document defines the detailed functional requirements for Sachi AI.

It decomposes the high-level functional requirements defined in the Product Requirements Document (PRD) into specific, testable system behaviors.

These requirements establish what the system must do, how it should behave under different conditions, and how its capabilities interact with business users, customers, AI agents, and external services.

### 1.2 Scope

This document covers the functional requirements for the initial Sachi AI release, including:

- Business workspace management.
- User and access management.
- AI agent configuration.
- WhatsApp integration.
- Product data management.
- Product catalog management.
- Product data synchronization.
- Knowledge base management.
- AI sales assistance.
- AI customer support.
- Unified inbox.
- Conversation management.

### 1.3 Requirement Conventions

Each requirement uses a unique identifier.

| Prefix | Description |
|---|---|
| FR-01 | Business Workspace Management |
| FR-02 | User and Access Management |
| FR-03 | AI Agent Configuration |
| FR-04 | WhatsApp Integration |
| FR-05 | Product Data Management |
| FR-06 | Product Catalog Management |
| FR-07 | Product Data Synchronization |
| FR-08 | Knowledge Base Management |
| FR-09 | AI Sales Assistance |
| FR-10 | AI Customer Support |
| FR-11 | Unified Inbox |
| FR-12 | Conversation Management |

Each detailed requirement follows this convention:

- **Must:** Mandatory behavior for the initial product release.
- **Should:** Expected capability that may be prioritized based on MVP scope.
- **May:** Optional capability for future releases.

---

## 2. Business Workspace Management

**Parent Requirement:** PRD FR-01

### 2.1 Workspace Creation

| ID | Requirement | Priority |
|---|---|---|
| FR-01.01 | The system must allow an authenticated business owner to create a new workspace. | Must |
| FR-01.02 | The system must require essential workspace information during creation, including business name and workspace identifier. | Must |
| FR-01.03 | The system must generate a unique workspace identifier. | Must |
| FR-01.04 | The system must associate the workspace creator with the workspace as its owner. | Must |
| FR-01.05 | The system must initialize default workspace settings after successful creation. | Must |

### 2.2 Workspace Management

| ID | Requirement | Priority |
|---|---|---|
| FR-01.06 | Authorized users must be able to view workspace information. | Must |
| FR-01.07 | Workspace owners must be able to update business profile information. | Must |
| FR-01.08 | The system must maintain the operational status of each workspace. | Must |
| FR-01.09 | The system must prevent unauthorized users from modifying workspace configurations. | Must |

### 2.3 Tenant Data Isolation

| ID | Requirement | Priority |
|---|---|---|
| FR-01.10 | The system must associate business-owned resources with their respective workspace. | Must |
| FR-01.11 | The system must ensure that users can only access resources belonging to workspaces they are authorized to access. | Must |
| FR-01.12 | The system must enforce workspace isolation across product catalogs, knowledge bases, conversations, integrations, and AI configurations. | Must |
| FR-01.13 | The system must reject requests that attempt to access resources belonging to unauthorized workspaces. | Must |

---

## 3. User and Access Management

**Parent Requirement:** Derived from PRD FR-01 and PRD NFR-01.

### 3.1 User Management

| ID | Requirement | Priority |
|---|---|---|
| FR-02.01 | The system must allow authorized business owners to invite users to their workspace. | Must |
| FR-02.02 | The system must associate invited users with the corresponding workspace. | Must |
| FR-02.03 | The system must allow authorized administrators to view workspace members. | Must |
| FR-02.04 | The system must allow authorized administrators to deactivate workspace membership. | Must |
| FR-02.05 | The system must prevent deactivated members from accessing workspace resources. | Must |

### 3.2 Role and Permission Management

| ID | Requirement | Priority |
|---|---|---|
| FR-02.06 | The system must support role-based access control for workspace members. | Must |
| FR-02.07 | The system must support business owner, business administrator, customer service agent, and sales representative roles. | Must |
| FR-02.08 | The system must validate user permissions before executing protected operations. | Must |
| FR-02.09 | The system must prevent users from performing operations outside their assigned permissions. | Must |

### 3.3 Authentication

| ID | Requirement | Priority |
|---|---|---|
| FR-02.10 | The system must authenticate users before granting access to protected workspace functionality. | Must |
| FR-02.11 | The system must support secure session or token-based authentication. | Must |
| FR-02.12 | The system must support logout and session invalidation. | Must |

---

## 4. AI Agent Configuration

**Parent Requirement:** PRD FR-02

### 4.1 Agent Configuration

| ID | Requirement | Priority |
|---|---|---|
| FR-03.01 | Authorized business users must be able to configure their AI agent. | Must |
| FR-03.02 | The system must allow users to define the AI agent's display name. | Must |
| FR-03.03 | The system must allow users to configure the AI agent's basic communication behavior. | Must |
| FR-03.04 | The system must allow users to provide business-specific instructions for the AI agent. | Must |
| FR-03.05 | The system must associate AI agent configurations with their respective workspace. | Must |
| FR-03.06 | The system must allow authorized users to update AI agent configurations. | Must |

### 4.2 Agent Activation

| ID | Requirement | Priority |
|---|---|---|
| FR-03.07 | The system must support agent activation and deactivation. | Must |
| FR-03.08 | The system must validate required configurations before allowing agent activation. | Must |
| FR-03.09 | The system must prevent inactive agents from autonomously processing customer conversations. | Must |
| FR-03.10 | The system must apply updated agent configurations to subsequent AI processing operations. | Must |

---

## 5. WhatsApp Integration

**Parent Requirement:** PRD FR-03

### 5.1 WhatsApp Account Connection

| ID | Requirement | Priority |
|---|---|---|
| FR-04.01 | The system must allow authorized business users to connect a WhatsApp Business account. | Must |
| FR-04.02 | The system must associate each WhatsApp connection with the correct workspace. | Must |
| FR-04.03 | The system must store integration configuration and credentials securely. | Must |
| FR-04.04 | The system must maintain the connection status of each WhatsApp integration. | Must |
| FR-04.05 | The system must allow authorized users to disconnect a WhatsApp integration. | Must |

### 5.2 Incoming Message Processing

| ID | Requirement | Priority |
|---|---|---|
| FR-04.06 | The system must receive incoming WhatsApp messages through the supported integration interface. | Must |
| FR-04.07 | The system must validate incoming webhook events. | Must |
| FR-04.08 | The system must identify the workspace associated with each incoming message. | Must |
| FR-04.09 | The system must identify the customer associated with the incoming message. | Must |
| FR-04.10 | The system must associate incoming messages with the appropriate conversation. | Must |
| FR-04.11 | The system must handle duplicate incoming events without creating duplicate message records. | Must |

### 5.3 Outgoing Message Processing

| ID | Requirement | Priority |
|---|---|---|
| FR-04.12 | The system must allow the AI agent to send responses through the connected WhatsApp integration. | Must |
| FR-04.13 | The system must allow authorized human agents to send messages through the unified inbox. | Must |
| FR-04.14 | The system must record outgoing message information and delivery status when available from the provider. | Must |
| FR-04.15 | The system must handle message delivery failures and make their status available to authorized users. | Must |

---

## 6. Product Data Management

**Parent Requirement:** PRD FR-04

### 6.1 Data Source Management

| ID | Requirement | Priority |
|---|---|---|
| FR-05.01 | The system must allow authorized business users to configure product data sources. | Must |
| FR-05.02 | The system must support CSV file uploads. | Must |
| FR-05.03 | The system must support Excel file uploads. | Must |
| FR-05.04 | The system must support online spreadsheet connections, including Google Sheets and Microsoft Excel Online. | Must |
| FR-05.05 | The system must support external API integrations for product data retrieval. | Must |
| FR-05.06 | The system must associate each data source with its respective workspace. | Must |
| FR-05.07 | The system must allow authorized users to view configured data sources. | Must |
| FR-05.08 | The system must allow authorized users to update or remove data source configurations. | Must |

### 6.2 File Import

| ID | Requirement | Priority |
|---|---|---|
| FR-05.09 | The system must validate uploaded file formats. | Must |
| FR-05.10 | The system must validate required file structure and column mappings. | Must |
| FR-05.11 | The system must allow users to map source columns to standardized product fields. | Must |
| FR-05.12 | The system must validate individual product records before importing them. | Must |
| FR-05.13 | The system must identify invalid records and provide corresponding error information. | Must |
| FR-05.14 | The system must provide an import summary after processing. | Must |
| FR-05.15 | The system must prevent invalid records from silently overwriting valid product information. | Must |

### 6.3 Product Data Processing

| ID | Requirement | Priority |
|---|---|---|
| FR-05.16 | The system must transform incoming product data into a standardized internal representation. | Must |
| FR-05.17 | The system must normalize supported product attributes. | Must |
| FR-05.18 | The system must preserve relevant source identifiers for traceability. | Must |
| FR-05.19 | The system must identify potential duplicate product records based on configured matching rules. | Must |
| FR-05.20 | The system must provide processing results for successful and failed records. | Must |

---

## 7. Product Catalog Management

**Parent Requirement:** PRD FR-05

### 7.1 Product Information

| ID | Requirement | Priority |
|---|---|---|
| FR-06.01 | The system must maintain a product catalog for each workspace. | Must |
| FR-06.02 | The system must support product names and unique product identifiers. | Must |
| FR-06.03 | The system must support product brands and categories. | Must |
| FR-06.04 | The system must support product descriptions. | Must |
| FR-06.05 | The system must support flexible product specifications and attributes. | Must |
| FR-06.06 | The system must support product pricing information. | Must |
| FR-06.07 | The system must support product availability and stock information. | Must |
| FR-06.08 | The system must support product images or image references. | Should |
| FR-06.09 | The system must allow authorized users to view product information. | Must |
| FR-06.10 | The system must allow authorized users to manually create and update product records. | Must |
| FR-06.11 | The system must support product activation and deactivation. | Must |

### 7.2 Product Specifications

| ID | Requirement | Priority |
|---|---|---|
| FR-06.12 | The system must support category-specific product attributes. | Must |
| FR-06.13 | The system must support technical specifications such as RAM, storage, processor, display, and connectivity. | Must |
| FR-06.14 | The system must support products with different specification structures. | Must |
| FR-06.15 | The system must preserve the relationship between a product and its specifications. | Must |
| FR-06.16 | The system must allow product specifications to be searched and retrieved by AI capabilities. | Must |

### 7.3 Pricing and Stock Information

| ID | Requirement | Priority |
|---|---|---|
| FR-06.17 | The system must maintain pricing information separately from general product specifications. | Must |
| FR-06.18 | The system must maintain stock information separately from general product specifications. | Must |
| FR-06.19 | The system must associate pricing and stock information with the corresponding product and workspace. | Must |
| FR-06.20 | The system must maintain source and update timestamp information for pricing and stock data. | Must |
| FR-06.21 | The system must distinguish unavailable or unknown stock information from zero stock. | Must |

---

## 8. Product Data Synchronization

**Parent Requirement:** PRD FR-06

### 8.1 Synchronization Execution

| ID | Requirement | Priority |
|---|---|---|
| FR-07.01 | The system must support synchronization between configured product data sources and the internal product catalog. | Must |
| FR-07.02 | The system must support event-driven synchronization where the external source provides such capabilities. | Must |
| FR-07.03 | The system must support scheduled or polling-based synchronization where event-driven updates are unavailable. | Must |
| FR-07.04 | The system must support manual synchronization initiated by authorized users. | Must |
| FR-07.05 | The system must identify new, updated, and removed source records. | Must |
| FR-07.06 | The system must process synchronization operations without unintentionally duplicating product records. | Must |
| FR-07.07 | The system must preserve existing valid catalog data when a synchronization operation fails. | Must |

### 8.2 Synchronization Monitoring

| ID | Requirement | Priority |
|---|---|---|
| FR-07.08 | The system must maintain the status of each synchronization operation. | Must |
| FR-07.09 | The system must record synchronization start and completion timestamps. | Must |
| FR-07.10 | The system must record synchronization errors and relevant diagnostic information. | Must |
| FR-07.11 | Authorized users must be able to view synchronization history. | Must |
| FR-07.12 | The system must identify product information that may be outdated based on configured freshness rules. | Must |
| FR-07.13 | The system must provide synchronization summaries, including successful and failed records. | Must |

### 8.3 Data Consistency

| ID | Requirement | Priority |
|---|---|---|
| FR-07.14 | The system must apply consistent data mapping rules during synchronization. | Must |
| FR-07.15 | The system must prevent incomplete synchronization operations from exposing partially committed data as a completed update. | Must |
| FR-07.16 | The system must preserve source references for synchronized product records. | Must |
| FR-07.17 | The system must apply configured conflict resolution rules when multiple data sources provide overlapping information. | Must |

---

## 9. Knowledge Base Management

**Parent Requirement:** PRD FR-07

### 9.1 Knowledge Source Management

| ID | Requirement | Priority |
|---|---|---|
| FR-08.01 | The system must allow authorized business users to provide business-specific knowledge sources. | Must |
| FR-08.02 | The system must associate each knowledge source with its respective workspace. | Must |
| FR-08.03 | The system must support uploading supported knowledge documents. | Must |
| FR-08.04 | The system must support maintaining knowledge source metadata. | Must |
| FR-08.05 | The system must allow authorized users to view and manage knowledge sources. | Must |
| FR-08.06 | The system must support removing or deactivating knowledge sources. | Must |

### 9.2 Knowledge Processing

| ID | Requirement | Priority |
|---|---|---|
| FR-08.07 | The system must extract textual content from supported knowledge documents. | Must |
| FR-08.08 | The system must process knowledge content into searchable representations. | Must |
| FR-08.09 | The system must maintain a relationship between processed knowledge and its original source. | Must |
| FR-08.10 | The system must update searchable knowledge when its source content changes. | Must |
| FR-08.11 | The system must expose processing status and errors to authorized users. | Must |

### 9.3 Knowledge Retrieval

| ID | Requirement | Priority |
|---|---|---|
| FR-08.12 | The system must retrieve relevant knowledge based on customer inquiries. | Must |
| FR-08.13 | The system must restrict knowledge retrieval to the corresponding workspace. | Must |
| FR-08.14 | The system must provide retrieved knowledge as contextual input to AI response generation. | Must |
| FR-08.15 | The system must support identifying the source of retrieved knowledge. | Should |

---

## 10. AI Sales Assistance

**Parent Requirement:** PRD FR-08

### 10.1 Customer Intent Understanding

| ID | Requirement | Priority |
|---|---|---|
| FR-09.01 | The AI agent must identify product-related customer inquiries. | Must |
| FR-09.02 | The AI agent must identify relevant customer requirements from conversational messages. | Must |
| FR-09.03 | The AI agent must identify product preferences such as brand, category, specifications, and budget when provided. | Must |
| FR-09.04 | The AI agent must ask follow-up questions when essential product requirements are unclear. | Must |
| FR-09.05 | The AI agent must maintain relevant conversational context during product discovery. | Must |

### 10.2 Product Discovery

| ID | Requirement | Priority |
|---|---|---|
| FR-09.06 | The AI agent must search the product catalog based on customer requirements. | Must |
| FR-09.07 | The AI agent must retrieve relevant product specifications. | Must |
| FR-09.08 | The AI agent must consider product availability when recommending products. | Must |
| FR-09.09 | The AI agent must consider customer budget constraints when recommending products. | Must |
| FR-09.10 | The AI agent must return relevant products based on available catalog information. | Must |

### 10.3 Product Recommendations

| ID | Requirement | Priority |
|---|---|---|
| FR-09.11 | The AI agent must provide product recommendations based on customer requirements. | Must |
| FR-09.12 | The AI agent must explain why recommended products match customer requirements. | Must |
| FR-09.13 | The AI agent must present relevant product specifications in its responses. | Must |
| FR-09.14 | The AI agent must compare relevant products when requested. | Must |
| FR-09.15 | The AI agent must distinguish confirmed product information from unavailable information. | Must |
| FR-09.16 | The AI agent must avoid inventing product specifications, prices, or stock information. | Must |

---

## 11. AI Customer Support

**Parent Requirement:** PRD FR-09

### 11.1 Inquiry Classification

| ID | Requirement | Priority |
|---|---|---|
| FR-10.01 | The AI agent must identify common customer support inquiries. | Must |
| FR-10.02 | The AI agent must classify inquiries into supported categories. | Must |
| FR-10.03 | The AI agent must distinguish product inquiries from business policy and support inquiries. | Must |

### 11.2 Support Response Generation

| ID | Requirement | Priority |
|---|---|---|
| FR-10.04 | The AI agent must retrieve relevant product information when answering product-related inquiries. | Must |
| FR-10.05 | The AI agent must retrieve relevant business knowledge when answering policy-related inquiries. | Must |
| FR-10.06 | The AI agent must generate responses using the corresponding workspace context. | Must |
| FR-10.07 | The AI agent must indicate when available information is insufficient to provide a reliable answer. | Must |
| FR-10.08 | The AI agent must not present unsupported business policies or warranty conditions as confirmed information. | Must |

### 11.3 Escalation

| ID | Requirement | Priority |
|---|---|---|
| FR-10.09 | The AI agent must identify inquiries that require human assistance. | Must |
| FR-10.10 | The AI agent must support escalation when a customer explicitly requests a human agent. | Must |
| FR-10.11 | The AI agent must support escalation when available information is insufficient. | Must |
| FR-10.12 | The AI agent must initiate the human handoff process when escalation conditions are met. | Must |

---

## 12. Unified Inbox

**Parent Requirement:** PRD FR-10

### 12.1 Conversation Inbox

| ID | Requirement | Priority |
|---|---|---|
| FR-11.01 | The system must provide a unified inbox for authorized human agents. | Must |
| FR-11.02 | The system must display conversations associated with the agent's authorized workspace. | Must |
| FR-11.03 | The system must display customer information and conversation history. | Must |
| FR-11.04 | The system must display conversation status and ownership. | Must |
| FR-11.05 | The system must support identifying conversations requiring human attention. | Must |
| FR-11.06 | The system should support filtering conversations by status and assignment. | Should |

### 12.2 Human Takeover

| ID | Requirement | Priority |
|---|---|---|
| FR-11.07 | Authorized agents must be able to take ownership of AI-handled conversations. | Must |
| FR-11.08 | The system must transition the conversation into human-handled mode after a successful takeover. | Must |
| FR-11.09 | The system must suspend autonomous AI responses while a conversation is under human control. | Must |
| FR-11.10 | The system must make conversation history available to the assigned human agent. | Must |
| FR-11.11 | The system must prevent conflicting AI and human responses during human takeover. | Must |

### 12.3 Human Responses

| ID | Requirement | Priority |
|---|---|---|
| FR-11.12 | Authorized agents must be able to send messages to customers through the inbox. | Must |
| FR-11.13 | The system must associate outgoing human messages with the corresponding conversation. | Must |
| FR-11.14 | The system must record the identity of the human agent responsible for each outgoing message. | Must |
| FR-11.15 | The system must expose message delivery status when available. | Must |

### 12.4 Conversation Assignment

| ID | Requirement | Priority |
|---|---|---|
| FR-11.16 | Authorized agents must be able to assign conversations to eligible workspace members. | Must |
| FR-11.17 | The system must maintain the current conversation assignee. | Must |
| FR-11.18 | The system must update conversation ownership after successful assignment. | Must |
| FR-11.19 | The system must prevent unauthorized users from assigning conversations. | Must |

### 12.5 Return to AI Handling

| ID | Requirement | Priority |
|---|---|---|
| FR-11.20 | Authorized agents must be able to return eligible conversations to AI handling. | Must |
| FR-11.21 | The system must validate the conversation state before returning control to AI. | Must |
| FR-11.22 | The system must resume autonomous AI processing after a successful transition. | Must |
| FR-11.23 | The system must preserve conversation history across AI and human handling transitions. | Must |

---

## 13. Conversation Management

**Parent Requirement:** PRD FR-11

### 13.1 Conversation Lifecycle

| ID | Requirement | Priority |
|---|---|---|
| FR-12.01 | The system must create or retrieve a conversation when a customer sends a message through a connected channel. | Must |
| FR-12.02 | The system must associate each conversation with a workspace and customer. | Must |
| FR-12.03 | The system must maintain the current conversation status. | Must |
| FR-12.04 | The system must support AI-handled and human-handled conversation modes. | Must |
| FR-12.05 | The system must support conversation resolution and reopening. | Must |
| FR-12.06 | The system must maintain conversation timestamps. | Must |

### 13.2 Message History

| ID | Requirement | Priority |
|---|---|---|
| FR-12.07 | The system must maintain incoming and outgoing message history. | Must |
| FR-12.08 | The system must associate messages with their corresponding conversation. | Must |
| FR-12.09 | The system must record message direction and sender information. | Must |
| FR-12.10 | The system must preserve message ordering based on available event timestamps. | Must |
| FR-12.11 | The system must maintain message delivery and processing statuses where applicable. | Must |

### 13.3 Conversation Context

| ID | Requirement | Priority |
|---|---|---|
| FR-12.12 | The system must provide relevant conversation history to the AI agent during response generation. | Must |
| FR-12.13 | The system must preserve relevant context when transitioning between AI and human handling. | Must |
| FR-12.14 | Authorized agents must be able to review previous customer interactions within their workspace. | Must |

---

## 14. Requirement Dependencies

The following dependencies describe important relationships between functional capabilities.

| Requirement | Depends On |
|---|---|
| FR-03 AI Agent Configuration | FR-01 Workspace Management |
| FR-04 WhatsApp Integration | FR-01 Workspace Management, FR-02 User and Access Management |
| FR-05 Product Data Management | FR-01 Workspace Management |
| FR-06 Product Catalog Management | FR-05 Product Data Management |
| FR-07 Product Data Synchronization | FR-05 Product Data Management, FR-06 Product Catalog |
| FR-08 Knowledge Base Management | FR-01 Workspace Management |
| FR-09 AI Sales Assistance | FR-03 AI Agent Configuration, FR-04 WhatsApp Integration, FR-06 Product Catalog |
| FR-10 AI Customer Support | FR-03 AI Agent Configuration, FR-04 WhatsApp Integration, FR-08 Knowledge Base |
| FR-11 Unified Inbox | FR-02 User and Access Management, FR-12 Conversation Management |
| FR-12 Conversation Management | FR-01 Workspace Management, FR-04 WhatsApp Integration |

---

## 15. Requirement Traceability

The following table maps detailed functional requirements to their parent PRD requirements.

| PRD Requirement | Detailed Requirements |
|---|---|
| FR-01 Business Workspace Management | FR-01, FR-02 |
| FR-02 AI Agent Configuration | FR-03 |
| FR-03 WhatsApp Integration | FR-04 |
| FR-04 Product Data Management | FR-05 |
| FR-05 Product Catalog | FR-06 |
| FR-06 Product Data Synchronization | FR-07 |
| FR-07 Knowledge Base Management | FR-08 |
| FR-08 AI Sales Assistant | FR-09 |
| FR-09 AI Customer Support | FR-10 |
| FR-10 Unified Inbox | FR-11 |
| FR-11 Conversation Management | FR-12 |

---

## 16. Open Questions and Future Decisions

The following topics require further clarification during product discovery and system design.

1. **Workspace Membership:** Can one user belong to multiple business workspaces?
2. **Workspace Ownership:** Can a workspace have multiple owners?
3. **Role Customization:** Will businesses be able to define custom roles and permissions?
4. **Product Identity:** How should the system identify the same product across multiple data sources?
5. **Multiple Data Sources:** How should conflicting product attributes, prices, and stock information be resolved?
6. **Product Variants:** How should the system represent variants such as different storage capacities, colors, or configurations?
7. **Stock Management:** Will the initial release support multiple warehouse or store locations?
8. **Real-Time Synchronization:** Which external sources support event-driven updates, and which require polling?
9. **AI Handoff:** What exact conditions should trigger automatic human escalation?
10. **Conversation Assignment:** Will conversations support automatic assignment or only manual assignment in the initial release?
11. **AI Context:** How much conversation history should be available during AI response generation?
12. **WhatsApp Integration:** Which WhatsApp Business Platform onboarding and connection model will be supported?

These decisions should be resolved before implementing the corresponding domain models and workflows.

---

## 17. Document Maintenance

This document should evolve as product requirements become more detailed and system design decisions are finalized.

Any requirement changes should be reviewed against:

- Product Requirements Document (PRD).
- Non-Functional Requirements.
- Use Cases.
- System Workflows.
- Domain Model.
- API Contracts.
- Implementation Issues.

All requirement identifiers should remain stable once referenced by implementation tasks or technical documentation.