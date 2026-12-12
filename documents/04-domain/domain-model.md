# Sachi AI — Domain Model

## 1. Introduction

### 1.1 Purpose

This document defines the conceptual domain model of Sachi AI.

It identifies the core domain concepts, entities, value objects, aggregate boundaries, relationships, business rules, and domain events required to support the functional requirements.

The domain model serves as the foundation for subsequent architecture design, data modeling, API contracts, and implementation planning.

### 1.2 Scope

The domain model covers the following business capabilities:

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

### 1.3 Modeling Principles

The following principles guide the domain model:

1. **Workspace ownership:** Business-owned resources belong to a specific business workspace.
2. **Tenant isolation:** Business data must remain isolated between workspaces.
3. **Domain independence:** Domain concepts should not depend on database, ORM, API, or framework implementations.
4. **Flexible product modeling:** Product specifications and attributes must accommodate different product categories and business requirements.
5. **Separation of concerns:** Product identity, technical specifications, pricing, and inventory have separate responsibilities.
6. **External data integration:** External systems may remain the source of truth for synchronized information, while Sachi AI maintains an internal representation for application use.
7. **Explicit lifecycle management:** Important business processes, such as synchronization and conversation handling, must have explicit states and transitions.

---

# 2. Domain Overview

Sachi AI is organized into several business domains.

| Domain | Responsibility |
|---|---|
| Business Management | Manage workspaces and workspace members. |
| AI Agent Management | Configure and control AI agents. |
| Channel Integration | Manage communication channel connections. |
| Product Catalog | Manage internal product information, specifications, offers, and inventory data. |
| Product Data Integration | Import, synchronize, and map external product data. |
| Knowledge Management | Manage business-specific knowledge sources. |
| Customer Engagement | Manage customer conversations and messages. |
| AI Sales and Support | Support product discovery, recommendations, and customer inquiries. |
| Human Inbox | Support human takeover, assignment, and conversation resolution. |

## 2.1 High-Level Domain Relationship

```mermaid
flowchart TD
    Workspace[BusinessWorkspace]

    Workspace --> Membership[WorkspaceMember]
    Workspace --> Agent[AIAgent]
    Workspace --> Channel[ChannelConnection]
    Workspace --> Catalog[ProductCatalog]
    Workspace --> Knowledge[KnowledgeSource]
    Workspace --> Conversation[Conversation]

    Catalog --> Product[Product]
    Catalog --> DataSource[DataSource]

    Product --> Offer[ProductOffer]
    Product --> Inventory[InventorySnapshot]
    Product --> Mapping[ProductSourceMapping]

    DataSource --> ImportJob[DataImportJob]

    Knowledge --> Document[KnowledgeDocument]

    Conversation --> Message[ChannelMessage]
    Conversation --> Assignment[AgentAssignment]
    Conversation --> Handoff[HandoffRequest]
```

This diagram represents conceptual relationships rather than database foreign keys or implementation dependencies.

---

# 3. Business Management Domain

The Business Management Domain manages business workspaces, user membership, and access control.

## 3.1 BusinessWorkspace

Represents an independent business workspace within Sachi AI.

A workspace owns its business-specific resources, including product catalogs, AI configurations, integrations, knowledge sources, and customer conversations.

**Attributes:**

| Attribute | Description |
|---|---|
| Id | Unique workspace identifier. |
| Name | Business name. |
| WorkspaceCode | Unique workspace identifier or code. |
| Status | Current workspace operational status. |
| CreatedAt | Workspace creation timestamp. |
| UpdatedAt | Last modification timestamp. |

**Responsibilities:**

- Maintain workspace identity and business information.
- Manage workspace operational status.
- Establish ownership of business resources.
- Enforce workspace-level data isolation.

**Relationships:**

- Has one or more WorkspaceMembers.
- Owns a ProductCatalog.
- Owns one or more AIAgents, subject to the supported agent configuration.
- Owns ChannelConnections.
- Owns KnowledgeSources.
- Owns Conversations.

## 3.2 UserAccount

Represents an authenticated user of Sachi AI.

A user account represents a person who can access one or more business workspaces.

**Attributes:**

- Id
- EmailAddress
- DisplayName
- AuthenticationStatus
- CreatedAt

**Responsibilities:**

- Represent user identity.
- Support authentication.
- Participate in workspace membership.

Authentication credentials and session management belong to the authentication infrastructure and are not modeled as domain entities here.

## 3.3 WorkspaceMember

Represents the membership of a user in a business workspace.

**Attributes:**

- Id
- WorkspaceId
- UserId
- Role
- Status
- JoinedAt

**Responsibilities:**

- Associate a user with a workspace.
- Define the user's workspace role.
- Control membership activation and deactivation.

**Relationships:**

- References one BusinessWorkspace.
- References one UserAccount.

## 3.4 WorkspaceRole

Defines the role assigned to a workspace member.

Initial supported roles:

- BusinessOwner
- BusinessAdministrator
- CustomerServiceAgent
- SalesRepresentative

Role-based permission validation is part of the application authorization mechanism.

---

# 4. AI Agent Management Domain

The AI Agent Management Domain represents the configuration and operational state of business-specific AI agents.

## 4.1 AIAgent

Represents an AI agent configured for a business workspace.

**Attributes:**

- Id
- WorkspaceId
- DisplayName
- CommunicationBehavior
- BusinessInstructions
- AutonomyMode
- Status
- CreatedAt
- UpdatedAt

**Responsibilities:**

- Maintain agent configuration.
- Define communication behavior.
- Maintain business-specific instructions.
- Control activation and deactivation.
- Define the permitted level of AI autonomy.

**Relationships:**

- Belongs to a BusinessWorkspace.
- Uses the workspace's ProductCatalog.
- Uses the workspace's KnowledgeSources.
- Processes eligible Conversations.

## 4.2 AutonomyMode

Defines the level of autonomy granted to an AI agent.

Initial conceptual values:

- Autonomous: AI can handle eligible customer interactions independently.
- Assisted: AI requires additional human involvement or approval for defined operations.
- Hybrid: AI handles routine interactions and escalates selected cases to human agents.

The exact operational behavior of each mode should be defined in the AI agent workflow and architecture.

## 4.3 AIAgentStatus

Possible values:

- Draft
- Active
- Inactive

An inactive agent must not autonomously process customer conversations.

---

# 5. Channel Integration Domain

The Channel Integration Domain represents communication channel connections between Sachi AI and external messaging providers.

## 5.1 ChannelConnection

Represents a communication channel connected to a business workspace.

**Attributes:**

- Id
- WorkspaceId
- ChannelType
- ExternalAccountId
- ConnectionStatus
- ConnectedAt
- DisconnectedAt

**Responsibilities:**

- Associate a communication channel with a workspace.
- Maintain connection status.
- Represent the external channel account.

**Relationships:**

- Belongs to a BusinessWorkspace.
- Can be referenced by Conversations.

For the initial release, the supported channel type is WhatsApp.

## 5.2 ChannelType

Initial value:

- WhatsApp

The model allows additional channel types in future releases.

## 5.3 ConnectionStatus

Possible values:

- Pending
- Connected
- Disconnected
- Failed

Provider credentials, access tokens, webhook secrets, and encryption mechanisms belong to the integration infrastructure.

---

# 6. Product Catalog Domain

The Product Catalog Domain is responsible for maintaining the internal representation of products belonging to each business workspace.

Each BusinessWorkspace owns an independent ProductCatalog.

Product information must not be shared between workspaces by default, even when two businesses sell the same product model.

## 6.1 ProductCatalog

Represents the product catalog owned by a business workspace.

**Attributes:**

- Id
- WorkspaceId
- Name
- Status
- CreatedAt
- UpdatedAt

**Responsibilities:**

- Maintain the collection of products belonging to a workspace.
- Manage product categorization.
- Define catalog-specific attribute structures.
- Provide the internal product information used by product discovery and AI capabilities.

**Relationships:**

- Belongs to one BusinessWorkspace.
- Contains Products.
- Contains ProductCategories.
- Has associated DataSources.

## 6.2 Product

Represents an individual product within a ProductCatalog.

Product represents the identity and general information of an item, independently of its current pricing and stock information.

**Attributes:**

- Id
- CatalogId
- ProductCode
- Name
- Brand
- CategoryId
- Description
- Status
- CreatedAt
- UpdatedAt

**Responsibilities:**

- Maintain product identity.
- Maintain general product information.
- Associate the product with its category.
- Maintain its technical specifications and flexible attributes.
- Provide product information for search, retrieval, comparison, and recommendation.

**Relationships:**

- Belongs to one ProductCatalog.
- References one ProductCategory.
- Has ProductSpecifications.
- Has ProductAttributes.
- Can have one or more ProductOffers.
- Can have one or more InventorySnapshots.
- Can have one or more ProductSourceMappings.

ProductCode identifies a product within its catalog according to the catalog's identity rules.

## 6.3 ProductCategory

Represents the classification of products within a ProductCatalog.

**Attributes:**

- Id
- CatalogId
- Name
- Description
- ParentCategoryId

**Responsibilities:**

- Organize products into categories.
- Support category-specific product attributes.
- Support hierarchical product classification where required.

Examples:

- Smartphones
- Laptops
- Tablets
- Monitors
- Accessories

A category belongs to a specific catalog. Different workspaces may define different category structures.

## 6.4 ProductSpecifications

Represents the technical specifications of a product.

Specifications are maintained separately from pricing and inventory information.

**Examples:**

For a laptop:

- Processor
- RAM
- Storage
- Display
- Graphics
- OperatingSystem
- Connectivity

For a smartphone:

- Processor
- RAM
- InternalStorage
- DisplaySize
- BatteryCapacity
- Camera
- OperatingSystem

**Responsibilities:**

- Represent technical product specifications.
- Support category-specific specification structures.
- Provide structured information for product filtering and comparison.

Specifications should use structured values whenever possible, rather than storing all technical information as unstructured text.

## 6.5 ProductAttribute

Represents an additional flexible attribute associated with a product.

**Attributes:**

- Name
- Value
- DataType
- Unit
- AttributeDefinitionId

**Responsibilities:**

- Support business-specific product attributes.
- Accommodate attributes that are not part of the standard specification structure.
- Preserve the meaning and data type of each attribute.

Product attributes should be validated against the relevant catalog or category attribute definitions when configured.

## 6.6 ProductAttributeDefinition

Defines an attribute that can be used by products within a catalog or category.

**Attributes:**

- Id
- CatalogId
- CategoryId
- Name
- DataType
- Unit
- IsRequired
- IsFilterable

**Responsibilities:**

- Define supported custom product attributes.
- Specify attribute data types.
- Define required and optional attributes.
- Support category-specific attribute configuration.

The model should support a hybrid approach:

- Standard attributes provided by Sachi AI.
- Additional custom attributes defined by the business owner.

The standard attribute library and its administration are separate concerns from individual product records.

## 6.7 ProductOffer

Represents commercial information associated with a product.

Pricing is separate from product specifications because it may change independently.

**Attributes:**

- Id
- ProductId
- Price
- Currency
- OfferStatus
- SourceReference
- LastUpdatedAt
- ValidUntil

**Responsibilities:**

- Maintain product pricing information.
- Associate pricing with its source.
- Track when pricing information was last updated.
- Represent the availability of a price for customer-facing operations.

A product may have multiple offers when different stores, sales channels, or commercial arrangements are supported.

For the initial release, the exact offer granularity can be simplified according to MVP requirements.

## 6.8 InventorySnapshot

Represents a snapshot of product inventory or availability information.

**Attributes:**

- Id
- ProductId
- Quantity
- AvailabilityStatus
- LocationReference
- SourceReference
- LastUpdatedAt

**Responsibilities:**

- Maintain the latest known inventory information.
- Track the origin of stock information.
- Distinguish unavailable information from zero stock.
- Support freshness evaluation.

An unknown stock quantity must not be interpreted as zero stock.

InventorySnapshot represents the latest known information and does not replace the inventory management responsibilities of an external ERP, POS, or inventory system.

---

# 7. Product Data Integration Domain

The Product Data Integration Domain manages the ingestion, mapping, synchronization, and traceability of product information from different data sources.

Sachi AI maintains an internal normalized product catalog regardless of whether the original data comes from file uploads or external integrations.

## 7.1 DataSource

Represents a source from which product data is obtained.

**Attributes:**

- Id
- WorkspaceId
- CatalogId
- SourceType
- Name
- SourceStatus
- SynchronizationMode
- CreatedAt
- UpdatedAt

**Responsibilities:**

- Represent an external or uploaded product data source.
- Associate the source with the correct workspace and catalog.
- Define the source integration type.
- Maintain source configuration status.

Initial supported source types:

- CSVUpload
- ExcelUpload
- GoogleSheets
- ExcelOnline
- ExternalAPI

## 7.2 DataImportJob

Represents a product data import or synchronization execution.

**Attributes:**

- Id
- DataSourceId
- JobType
- Status
- StartedAt
- CompletedAt
- TotalRecords
- SuccessfulRecords
- FailedRecords
- ErrorSummary

**Responsibilities:**

- Track import and synchronization execution.
- Maintain processing status.
- Record successful and failed records.
- Provide execution history and diagnostic information.

Possible job types:

- InitialImport
- FullSynchronization
- IncrementalSynchronization
- ManualSynchronization

Possible statuses:

- Pending
- Processing
- Completed
- PartiallyCompleted
- Failed
- Cancelled

## 7.3 FieldMapping

Defines the mapping between external source fields and standardized internal product fields.

**Attributes:**

- Id
- DataSourceId
- SourceField
- TargetField
- TransformationRule
- IsRequired

**Responsibilities:**

- Map external data structures into the internal product representation.
- Support field transformation and normalization.
- Maintain reusable mapping configurations.

For example:

| External Field | Internal Field |
|---|---|
| item_code | Product.ProductCode |
| product_name | Product.Name |
| ram_size | ProductSpecifications.RAM |
| processor_name | ProductSpecifications.Processor |
| selling_price | ProductOffer.Price |
| available_qty | InventorySnapshot.Quantity |

## 7.4 ProductSourceMapping

Represents the relationship between an internal product and a corresponding external product record.

**Attributes:**

- Id
- ProductId
- DataSourceId
- ExternalRecordId
- ExternalProductCode
- LastMatchedAt

**Responsibilities:**

- Link an internal product to its external source records.
- Preserve source identifiers.
- Support synchronization of existing products.
- Help prevent duplicate internal product records.

A single internal product may be associated with multiple external records when different systems provide different information about that product.

## 7.5 SyncPolicy

Defines the synchronization behavior for a DataSource.

**Attributes:**

- Id
- DataSourceId
- SynchronizationMode
- SynchronizationFrequency
- ConflictResolutionStrategy
- FreshnessThreshold

**Responsibilities:**

- Define how and when product data is synchronized.
- Define source precedence when multiple sources provide overlapping information.
- Define the freshness threshold for synchronized data.

Initial synchronization direction:

- External source to Sachi AI for connected sources.
- Sachi AI manages data imported through direct CSV/Excel uploads.

Outbound synchronization to external systems is not assumed in the initial model.

Two-way synchronization can be introduced as an additional capability when required.

## 7.6 Product Data Ownership and Source of Truth

The internal catalog is the normalized representation used by Sachi AI.

The authoritative source depends on how the business provides its data.

| Data Source | Source of Truth | Internal Representation |
|---|---|---|
| CSV Upload | Sachi AI after import | Yes |
| Excel Upload | Sachi AI after import | Yes |
| Google Sheets | Google Sheets | Yes |
| Excel Online | Excel Online | Yes |
| External API | Business external system | Yes |

Product information and dynamic commercial information have different update characteristics.

| Information | Internal Storage | External Source |
|---|---|---|
| Product identity | Maintained | May provide source data |
| Description | Maintained | May provide source data |
| Specifications | Maintained | May provide source data |
| Custom attributes | Maintained | May provide source data |
| Price | Cached or maintained | Authoritative when integrated |
| Stock | Cached or maintained | Authoritative when integrated |

The exact authority for each field must be configurable when multiple data sources provide overlapping information.

---

# 8. Knowledge Management Domain

The Knowledge Management Domain maintains business-specific information used by AI agents when responding to customer inquiries.

## 8.1 KnowledgeSource

Represents a business-specific knowledge source.

**Attributes:**

- Id
- WorkspaceId
- Name
- SourceType
- SourceStatus
- CreatedAt
- UpdatedAt

**Responsibilities:**

- Represent an uploaded knowledge document or supported knowledge source.
- Maintain source metadata.
- Track processing status.
- Support activation, deactivation, and removal.

## 8.2 KnowledgeDocument

Represents a processed knowledge document or logical document representation.

**Attributes:**

- Id
- KnowledgeSourceId
- Title
- ContentReference
- ProcessingStatus
- LastProcessedAt

**Responsibilities:**

- Maintain the relationship between processed content and its original source.
- Represent the document used for knowledge retrieval.
- Track document processing status.

Document extraction, chunking, embedding generation, and vector indexing belong to the knowledge processing infrastructure.

---

# 9. Customer Engagement Domain

The Customer Engagement Domain manages customer identities, conversations, and message history.

## 9.1 CustomerReference

Represents a customer identity within a business workspace.

**Attributes:**

- Id
- WorkspaceId
- DisplayName
- PrimaryContact
- ExternalCustomerReference
- CreatedAt

**Responsibilities:**

- Identify customers interacting with a business.
- Associate customers with their conversations.
- Maintain available customer reference information.

Customer identity is workspace-scoped. The same person interacting with two different businesses may have separate CustomerReference records.

## 9.2 Conversation

Represents an interaction between a customer and a business through a connected communication channel.

**Attributes:**

- Id
- WorkspaceId
- CustomerReferenceId
- ChannelConnectionId
- Status
- HandlingMode
- AssignedMemberId
- StartedAt
- LastMessageAt
- ResolvedAt

**Responsibilities:**

- Maintain conversation lifecycle.
- Associate messages with the correct customer and workspace.
- Track current handling mode.
- Maintain assignment information.
- Preserve conversation context.

**Relationships:**

- Belongs to a BusinessWorkspace.
- References a CustomerReference.
- References a ChannelConnection.
- Contains ChannelMessages.
- May have HandoffRequests.
- May have an AgentAssignment.

## 9.3 ConversationStatus

Represents the lifecycle state of a conversation.

Possible values:

- Open
- Pending
- Resolved
- Closed

The exact transitions must be defined in the conversation workflow.

## 9.4 ConversationHandlingMode

Represents who currently controls the conversation.

Possible values:

- AI
- Human

ConversationStatus and ConversationHandlingMode represent different concepts and must not be combined.

For example:

- Open + AI: The AI agent is handling an active conversation.
- Open + Human: A human agent is handling an active conversation.
- Resolved + Human: The conversation has been resolved after human assistance.

## 9.5 ChannelMessage

Represents an individual incoming or outgoing message within a conversation.

**Attributes:**

- Id
- ConversationId
- Direction
- SenderType
- SenderReference
- Content
- MessageType
- DeliveryStatus
- ExternalMessageId
- SentAt
- ReceivedAt

**Responsibilities:**

- Maintain message content and direction.
- Associate messages with conversations.
- Record sender information.
- Track delivery and processing status.
- Preserve message ordering.

Possible message directions:

- Incoming
- Outgoing

Possible sender types:

- Customer
- AI
- HumanAgent
- System

## 9.6 MessageContent

Represents the content of a message.

It may include:

- Text
- Media references
- Message type
- Structured content metadata

The actual media storage and provider-specific payload representation belong to the channel integration infrastructure.

---

# 10. Human Inbox Domain

The Human Inbox Domain supports human intervention in AI-managed customer conversations.

## 10.1 HandoffRequest

Represents a request to transfer conversation handling from AI to a human agent.

**Attributes:**

- Id
- ConversationId
- Reason
- Status
- RequestedAt
- CompletedAt

**Responsibilities:**

- Record why human assistance is required.
- Initiate the human handoff process.
- Track handoff status.

Possible reasons include:

- CustomerRequestedHuman
- InsufficientInformation
- UnsupportedInquiry
- AIConfidenceThreshold
- BusinessDefinedCondition

## 10.2 AgentAssignment

Represents the assignment of a conversation to a human workspace member.

**Attributes:**

- Id
- ConversationId
- WorkspaceMemberId
- AssignedBy
- AssignedAt
- Status

**Responsibilities:**

- Associate a conversation with a human agent.
- Maintain assignment information.
- Support reassignment when permitted.

An assignment must reference an active workspace member with the appropriate permissions.

---

# 11. Value Objects

Value objects represent domain concepts that are defined by their values rather than independent identity.

The following value objects are proposed.

| Value Object | Responsibility |
|---|---|
| Money | Represents an amount and currency. |
| EmailAddress | Represents a validated email address. |
| PhoneNumber | Represents a normalized phone number. |
| ProductCode | Represents a product identifier within a catalog. |
| ProductSpecifications | Represents structured technical specifications. |
| ProductAttributeValue | Represents a typed product attribute value. |
| MessageContent | Represents message content. |
| ExternalRecordReference | Represents an external source record identifier. |
| HandoffReason | Represents the reason for human escalation. |
| FreshnessInformation | Represents the last update time and freshness state of dynamic information. |

Value objects should be immutable where practical.

---

# 12. Aggregate Roots and Boundaries

Aggregate roots define the consistency boundaries through which domain state is modified.

The following aggregate boundaries are proposed.

| Aggregate Root | Main Entities / Objects | Responsibility |
|---|---|---|
| BusinessWorkspace | Workspace settings | Manage workspace identity and lifecycle. |
| WorkspaceMember | Membership and role | Manage workspace membership. |
| AIAgent | Agent configuration | Maintain AI agent behavior and status. |
| ChannelConnection | Channel configuration | Maintain communication channel connection. |
| ProductCatalog | Product, ProductCategory, ProductAttributeDefinition | Maintain catalog structure and ownership. |
| Product | ProductSpecifications, ProductAttributes | Maintain product information. |
| ProductOffer | Pricing information | Maintain commercial offer information. |
| InventorySnapshot | Stock information | Maintain inventory snapshot information. |
| DataSource | FieldMapping, SyncPolicy | Maintain source configuration and mapping rules. |
| DataImportJob | Import processing summary | Track individual import or synchronization execution. |
| KnowledgeSource | KnowledgeDocument references | Maintain knowledge source lifecycle. |
| Conversation | ChannelMessages | Maintain conversation state and message history. |
| HandoffRequest | Handoff state | Manage a human handoff request. |
| AgentAssignment | Assignment information | Manage conversation assignment. |

### Aggregate Boundary Considerations

1. A ProductCatalog owns the catalog structure, but individual Product records should have their own aggregate boundary to avoid large aggregate operations.
2. ProductOffer and InventorySnapshot have independent lifecycles because price and stock may change more frequently than product specifications.
3. DataImportJob should be independently tracked because import and synchronization operations may involve large numbers of product records.
4. Conversation owns its message history conceptually, but message persistence may require a separate storage strategy when conversation volume increases.
5. Cross-aggregate operations should be coordinated through application services and domain events rather than directly modifying unrelated aggregates.

These boundaries are conceptual and should be validated during architecture and implementation planning.

---

# 13. Domain Relationships

The following table summarizes the major domain relationships.

| Parent | Relationship | Child |
|---|---|---|
| BusinessWorkspace | Owns | ProductCatalog |
| BusinessWorkspace | Has | WorkspaceMember |
| BusinessWorkspace | Owns | AIAgent |
| BusinessWorkspace | Owns | ChannelConnection |
| BusinessWorkspace | Owns | KnowledgeSource |
| BusinessWorkspace | Has | Conversation |
| ProductCatalog | Contains | Product |
| ProductCatalog | Defines | ProductCategory |
| ProductCatalog | Defines | ProductAttributeDefinition |
| Product | Has | ProductSpecifications |
| Product | Has | ProductAttributes |
| Product | Has | ProductOffer |
| Product | Has | InventorySnapshot |
| Product | Maps to | ProductSourceMapping |
| DataSource | Has | FieldMapping |
| DataSource | Uses | SyncPolicy |
| DataSource | Executes | DataImportJob |
| KnowledgeSource | Contains | KnowledgeDocument |
| Conversation | Has | ChannelMessages |
| Conversation | May have | HandoffRequest |
| Conversation | May have | AgentAssignment |
| CustomerReference | Participates in | Conversation |

---

# 14. Domain Events

Domain events represent significant business occurrences.

They can be used to coordinate processes across domain boundaries.

## 14.1 Business Management Events

- WorkspaceCreated
- WorkspaceUpdated
- WorkspaceActivated
- WorkspaceDeactivated
- WorkspaceMemberInvited
- WorkspaceMemberActivated
- WorkspaceMemberDeactivated
- WorkspaceMemberRoleChanged

## 14.2 AI Agent Events

- AIAgentConfigured
- AIAgentActivated
- AIAgentDeactivated

## 14.3 Channel Integration Events

- ChannelConnectionRequested
- ChannelConnected
- ChannelDisconnected
- ChannelConnectionFailed

## 14.4 Product Catalog Events

- ProductCatalogCreated
- ProductCreated
- ProductUpdated
- ProductActivated
- ProductDeactivated
- ProductCategoryCreated
- ProductSpecificationsUpdated
- ProductAttributesUpdated
- ProductOfferUpdated
- InventorySnapshotUpdated

## 14.5 Product Data Integration Events

- DataSourceConfigured
- DataSourceDisconnected
- DataImportStarted
- DataImportCompleted
- DataImportPartiallyCompleted
- DataImportFailed
- ProductDataSynchronized
- ProductDataSynchronizationFailed
- ProductSourceMappingCreated

## 14.6 Knowledge Management Events

- KnowledgeSourceCreated
- KnowledgeSourceUpdated
- KnowledgeSourceDeactivated
- KnowledgeDocumentProcessed
- KnowledgeProcessingFailed

## 14.7 Customer Engagement Events

- ConversationStarted
- MessageReceived
- AIResponseGenerated
- MessageSent
- MessageDeliveryFailed
- ConversationResolved
- ConversationReopened

## 14.8 Human Inbox Events

- HandoffRequested
- HandoffCompleted
- ConversationAssigned
- ConversationReassigned
- ConversationReturnedToAI

Domain events should describe completed business occurrences. Commands or requests to perform an operation should not be represented as completed domain events.

---

# 15. Important Domain Rules

The following rules establish important constraints across the domain.

## 15.1 Workspace Isolation

1. Every business-owned resource must belong to a specific workspace.
2. A workspace member can only access resources within authorized workspaces.
3. Product catalogs, knowledge sources, integrations, and conversations must remain isolated between workspaces.

## 15.2 Product Catalog

1. Each workspace owns an independent ProductCatalog.
2. A product must belong to exactly one ProductCatalog.
3. ProductCode must be unique within the applicable catalog identity rules.
4. Product specifications must be maintained separately from pricing and inventory information.
5. Product attributes must support category-specific and business-specific requirements.
6. Product deactivation must not unintentionally remove historical references.

## 15.3 Product Data Integration

1. Imported product records must be normalized before becoming part of the internal catalog.
2. External source identifiers must be preserved for traceability.
3. Synchronization must not unintentionally create duplicate products.
4. Invalid records must not silently overwrite valid product information.
5. Incomplete synchronization operations must not expose partially committed results as completed updates.
6. Conflicting source values must be handled according to configured source precedence or conflict resolution rules.

## 15.4 Price and Inventory

1. Price and stock information must be maintained separately from product specifications.
2. Dynamic data must retain source and last-update information.
3. Unknown stock information must not be interpreted as zero stock.
4. Cached information must be distinguishable from current verified information.
5. The AI agent must not present stale or unavailable information as confirmed current information.

## 15.5 AI Agent

1. An inactive AI agent must not autonomously process conversations.
2. AI responses must use the correct workspace context.
3. AI responses must not invent unsupported product specifications, prices, stock, or business policies.
4. AI autonomy must respect the configured handling mode and escalation rules.

## 15.6 Conversation Handling

1. A conversation must belong to one workspace and one customer reference.
2. A conversation must maintain its lifecycle status independently from its handling mode.
3. AI responses must be suspended while a conversation is under human control.
4. Only authorized workspace members can take over or assign conversations.
5. Conversation history must remain available when handling transitions between AI and human agents.

---

# 16. Mapping to Functional Requirements

The following table maps the domain concepts to the functional requirement groups.

| Functional Requirement | Relevant Domain Concepts |
|---|---|
| FR-01 Business Workspace Management | BusinessWorkspace |
| FR-02 User and Access Management | UserAccount, WorkspaceMember, WorkspaceRole |
| FR-03 AI Agent Configuration | AIAgent, AutonomyMode |
| FR-04 WhatsApp Integration | ChannelConnection, ChannelType |
| FR-05 Product Data Management | DataSource, DataImportJob, FieldMapping |
| FR-06 Product Catalog Management | ProductCatalog, Product, ProductCategory, ProductSpecifications, ProductAttributes, ProductOffer, InventorySnapshot |
| FR-07 Product Data Synchronization | DataSource, ProductSourceMapping, SyncPolicy, DataImportJob |
| FR-08 Knowledge Base Management | KnowledgeSource, KnowledgeDocument |
| FR-09 AI Sales Assistance | AIAgent, ProductCatalog, Product, ProductOffer, InventorySnapshot |
| FR-10 AI Customer Support | AIAgent, KnowledgeSource, KnowledgeDocument |
| FR-11 Unified Inbox | Conversation, AgentAssignment, HandoffRequest |
| FR-12 Conversation Management | Conversation, CustomerReference, ChannelMessage, ConversationStatus, ConversationHandlingMode |

---

# 17. Open Questions and Future Decisions

The following topics require further clarification before finalizing the domain model and implementation design.

## 17.1 Business Management

1. Can one UserAccount belong to multiple BusinessWorkspaces?
2. Can a workspace have multiple BusinessOwners?
3. Will businesses be allowed to define custom roles and permissions?

## 17.2 Product Catalog

4. How should product variants be represented? For example, the same laptop model with different RAM, storage, or color configurations.
5. Should ProductCode be unique only within a catalog, or should the system also support a separate external product identifier?
6. Will the initial release support multiple physical stores or warehouse locations?
7. Will businesses be able to define custom product categories and attribute definitions?
8. Can one product have multiple commercial offers from different stores or sales channels?

## 17.3 Product Data Integration

9. How should source precedence be configured when multiple data sources provide overlapping product information?
10. Should synchronization support only one-way synchronization in the initial release?
11. How should removed or deactivated external records affect the internal product catalog?
12. Which external integrations support event-driven synchronization, and which require polling?

## 17.4 AI Agent

13. Will each workspace support only one AI agent initially, or multiple specialized agents?
14. Which AI operations require human approval under Assisted or Hybrid autonomy?

## 17.5 Customer Engagement

15. Should a customer be identified separately for each channel or linked across multiple channels?
16. What is the conversation retention and reopening policy?
17. Will conversation assignment support automatic assignment in the initial release?

These decisions should be resolved progressively during architecture design and implementation planning. They do not all need to block the initial domain model.

---

# 18. Document Maintenance

This document should evolve as product requirements and architecture decisions become more detailed.

Any domain model changes should be reviewed against:

- Product Vision.
- Product Requirements Document.
- Functional Requirements.
- Non-Functional Requirements.
- Use Cases.
- System Workflows.
- Architecture Documentation.
- API Contracts.
- Implementation Issues.

Domain concepts should remain independent of infrastructure-specific implementation details.

The domain model describes business concepts and rules, not database tables or ORM classes.