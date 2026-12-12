# Sachi AI — Use Cases

## 1. Introduction

### 1.1 Purpose

This document defines the use cases for Sachi AI.

It describes how different actors interact with the system to accomplish specific business goals and how the system responds to their actions.

The use cases are derived from the Functional Requirements and provide a behavioral foundation for defining system workflows, domain models, and application architecture.

### 1.2 Scope

This document covers the primary use cases for the initial Sachi AI release, including:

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
- Human handoff and unified inbox.
- Conversation management.

### 1.3 Use Case Conventions

Each use case contains the following information:

| Element | Description |
|---|---|
| Use Case ID | Unique identifier for the use case. |
| Name | Name of the use case. |
| Primary Actor | Actor who initiates the interaction. |
| Supporting Actors | Other actors or external systems involved. |
| Description | Purpose of the use case. |
| Preconditions | Conditions that must be satisfied before execution. |
| Trigger | Event that initiates the use case. |
| Main Flow | Normal sequence of interactions. |
| Alternative Flows | Valid variations of the main flow. |
| Exception Flows | Error or failure scenarios. |
| Postconditions | Expected state after execution. |
| Related Requirements | Functional requirements associated with the use case. |

### 1.4 Actors

| Actor | Description |
|---|---|
| Business Owner | Owns and manages a business workspace. |
| Business Administrator | Manages workspace configurations, product data, and knowledge sources. |
| Customer Service Agent | Handles customer inquiries and escalated conversations. |
| Sales Representative | Assists customers with product inquiries and recommendations. |
| End Customer | Interacts with the AI agent or human agents through WhatsApp. |
| Sachi AI System | Core platform responsible for business operations and AI capabilities. |
| WhatsApp Business Platform | External messaging platform used for customer communication. |
| External Data Source | External spreadsheet, file, or API providing business product data. |
| LLM Provider | External AI service used for language understanding and response generation. |

---

# 2. Business Workspace Management

## UC-01: Register Business

**Primary Actor:** Business Owner

**Supporting Actors:** Sachi AI System

**Description:**

Allows a business owner to register an account and establish access to Sachi AI.

**Preconditions:**

- The user does not have an existing authenticated session.
- The user has access to a valid email address.

**Trigger:**

The user initiates the business registration process.

**Main Flow:**

1. The business owner opens the registration page.
2. The system displays the registration form.
3. The business owner provides the required registration information.
4. The system validates the submitted information.
5. The system checks whether the account already exists.
6. The system creates the user account.
7. The system confirms successful registration.
8. The business owner proceeds to workspace creation.

**Alternative Flows:**

- A1: If the email address is already registered, the system informs the user and provides the appropriate next step.
- A2: If required information is missing, the system requests the missing information.

**Exception Flows:**

- E1: If account creation fails, the system reports the failure without creating an inconsistent account.
- E2: If the registration service is unavailable, the system informs the user that registration cannot be completed.

**Postconditions:**

- A user account is created successfully.
- The user can authenticate using the registered credentials.

**Related Requirements:**

- FR-02.10
- FR-02.11

---

## UC-02: Create Business Workspace

**Primary Actor:** Business Owner

**Supporting Actors:** Sachi AI System

**Description:**

Allows a business owner to create an independent workspace for managing business operations.

**Preconditions:**

- The business owner is authenticated.

**Trigger:**

The business owner selects the option to create a workspace.

**Main Flow:**

1. The business owner opens workspace creation.
2. The system displays the workspace creation form.
3. The business owner provides business information.
4. The system validates the submitted information.
5. The system generates a unique workspace identifier.
6. The system creates the workspace.
7. The system assigns the creator as the workspace owner.
8. The system initializes default workspace configurations.
9. The system displays the newly created workspace.

**Alternative Flows:**

- A1: If the business owner already has an existing workspace, the system allows creation of another workspace if permitted by the account policy.
- A2: If optional business information is omitted, the system uses default values where applicable.

**Exception Flows:**

- E1: If workspace creation fails, the system does not create a partially initialized workspace.
- E2: If the workspace identifier conflicts with an existing identifier, the system generates another unique identifier.

**Postconditions:**

- A new workspace exists.
- The business owner is associated with the workspace.
- Workspace resources can be configured.

**Related Requirements:**

- FR-01.01 to FR-01.05

---

## UC-03: Manage Workspace Members

**Primary Actor:** Business Owner / Business Administrator

**Supporting Actors:** Sachi AI System

**Description:**

Allows authorized business users to invite, manage, and deactivate workspace members.

**Preconditions:**

- The user is authenticated.
- The user has permission to manage workspace members.

**Trigger:**

The user opens workspace member management.

**Main Flow:**

1. The user opens the workspace member management page.
2. The system displays existing workspace members.
3. The user selects the option to invite a new member.
4. The user provides the member's email address and assigned role.
5. The system validates the invitation information.
6. The system creates the invitation.
7. The system notifies the invited user.
8. The invited user accepts the invitation.
9. The system associates the user with the workspace and assigned role.

**Alternative Flows:**

- A1: The user updates an existing member's role.
- A2: The user deactivates an existing member's workspace membership.
- A3: The user views the current member list without making changes.

**Exception Flows:**

- E1: If the inviter does not have permission, the system rejects the operation.
- E2: If the invited user already belongs to the workspace, the system prevents duplicate membership.
- E3: If invitation delivery fails, the system records the invitation failure.

**Postconditions:**

- Workspace membership is created, updated, or deactivated.
- Member permissions reflect the current assigned role.

**Related Requirements:**

- FR-02.01 to FR-02.09

---

# 3. AI Agent Configuration

## UC-04: Configure AI Agent

**Primary Actor:** Business Owner / Business Administrator

**Supporting Actors:** Sachi AI System

**Description:**

Allows authorized business users to configure the identity and behavior of their AI agent.

**Preconditions:**

- The user is authenticated.
- The user has access to the workspace.
- The user has permission to manage AI agent settings.

**Trigger:**

The user opens AI agent configuration.

**Main Flow:**

1. The user opens the AI agent configuration page.
2. The system displays the current agent configuration.
3. The user updates the agent display name.
4. The user configures the agent's communication behavior.
5. The user provides business-specific instructions.
6. The system validates the submitted configuration.
7. The system saves the configuration.
8. The system confirms that the configuration has been updated.

**Alternative Flows:**

- A1: The user updates only selected configuration fields.
- A2: The user previews the configured agent behavior if preview functionality is available.

**Exception Flows:**

- E1: If the configuration contains invalid values, the system rejects the update.
- E2: If the user lacks the required permission, the system denies the operation.

**Postconditions:**

- The workspace has an updated AI agent configuration.
- Subsequent AI processing operations use the applicable configuration.

**Related Requirements:**

- FR-03.01 to FR-03.06

---

## UC-05: Activate AI Agent

**Primary Actor:** Business Owner / Business Administrator

**Supporting Actors:** Sachi AI System, WhatsApp Business Platform

**Description:**

Allows authorized business users to activate or deactivate their AI agent.

**Preconditions:**

- The user is authenticated.
- The AI agent has been configured.
- Required business integrations and knowledge configurations are available.

**Trigger:**

The user selects the activate or deactivate option.

**Main Flow:**

1. The user opens AI agent settings.
2. The user selects the activation option.
3. The system validates the required agent configuration.
4. The system verifies the required channel connection.
5. The system checks the agent's operational readiness.
6. The system activates the AI agent.
7. The system updates the agent status.
8. The system confirms successful activation.

**Alternative Flows:**

- A1: The user deactivates an active AI agent.
- A2: The system identifies incomplete configuration and displays the required actions.

**Exception Flows:**

- E1: If the WhatsApp integration is unavailable, activation is rejected when the integration is mandatory.
- E2: If activation fails, the system retains the previous operational status.

**Postconditions:**

- The AI agent is either active or inactive.
- The system respects the current activation status when processing customer messages.

**Related Requirements:**

- FR-03.07 to FR-03.10

---

# 4. WhatsApp Integration

## UC-06: Connect WhatsApp Business Account

**Primary Actor:** Business Owner / Business Administrator

**Supporting Actors:** Sachi AI System, WhatsApp Business Platform

**Description:**

Allows a business to connect its WhatsApp Business account to Sachi AI.

**Preconditions:**

- The user is authenticated.
- The user has permission to manage integrations.
- The business has the necessary WhatsApp Business account access.

**Trigger:**

The user selects the option to connect WhatsApp.

**Main Flow:**

1. The user opens the channel integration page.
2. The user selects WhatsApp.
3. The system initiates the supported account connection process.
4. The user completes the required authorization steps.
5. The external platform provides the required connection information.
6. The system validates the integration credentials and configuration.
7. The system associates the WhatsApp account with the workspace.
8. The system stores the integration credentials securely.
9. The system updates the integration status.
10. The system confirms successful connection.

**Alternative Flows:**

- A1: The user reconnects an existing disconnected integration.
- A2: The user disconnects an existing integration.

**Exception Flows:**

- E1: If external authorization fails, the system does not establish the connection.
- E2: If the credentials are invalid, the system rejects the integration.
- E3: If the external platform is unavailable, the system reports the connection failure.

**Postconditions:**

- A WhatsApp integration is associated with the workspace.
- The integration status reflects the actual connection state.

**Related Requirements:**

- FR-04.01 to FR-04.05

---

# 5. Product Data Management

## UC-07: Import Product Catalog from File

**Primary Actor:** Business Administrator

**Supporting Actors:** Sachi AI System

**Description:**

Allows a business administrator to import product information from CSV or Excel files.

**Preconditions:**

- The user is authenticated.
- The user has permission to manage product data.
- The workspace is active.

**Trigger:**

The administrator selects the product import option.

**Main Flow:**

1. The administrator opens product data management.
2. The administrator selects file import.
3. The administrator uploads a CSV or Excel file.
4. The system validates the file format.
5. The system reads the file structure.
6. The system displays available source columns.
7. The administrator maps source columns to standardized product fields.
8. The system validates the mapping configuration.
9. The system processes the product records.
10. The system identifies valid and invalid records.
11. The system imports valid records according to the configured import policy.
12. The system generates an import summary.
13. The system displays the import result.

**Alternative Flows:**

- A1: The administrator corrects column mappings before starting the import.
- A2: The administrator reviews invalid records and their validation errors.
- A3: The administrator retries the import after correcting the source file.

**Exception Flows:**

- E1: If the file format is unsupported, the system rejects the upload.
- E2: If the file cannot be parsed, the system reports the processing error.
- E3: If the import operation fails, the system preserves previously committed product data.

**Postconditions:**

- Valid product records are imported into the workspace catalog.
- Invalid records are reported.
- The import operation has a recorded result.

**Related Requirements:**

- FR-05.01 to FR-05.20

---

## UC-08: Connect Online Spreadsheet

**Primary Actor:** Business Administrator

**Supporting Actors:** Sachi AI System, External Data Source

**Description:**

Allows a business administrator to connect an online spreadsheet as a product data source.

**Preconditions:**

- The user is authenticated.
- The user has permission to manage data sources.
- The user has access to the external spreadsheet.

**Trigger:**

The administrator selects an online spreadsheet integration.

**Main Flow:**

1. The administrator opens product data source management.
2. The administrator selects an online spreadsheet provider.
3. The system initiates the authorization process.
4. The administrator grants the required permissions.
5. The administrator selects the spreadsheet to connect.
6. The system validates access to the selected spreadsheet.
7. The system retrieves the spreadsheet structure.
8. The administrator configures the source-to-product field mapping.
9. The system validates the mapping configuration.
10. The system saves the data source configuration.
11. The system performs the initial data synchronization.
12. The system displays the synchronization result.

**Alternative Flows:**

- A1: The administrator updates the selected spreadsheet or worksheet.
- A2: The administrator modifies column mappings.
- A3: The administrator reconnects an expired authorization.

**Exception Flows:**

- E1: If authorization fails, the system does not establish the connection.
- E2: If the spreadsheet is inaccessible, the system reports the access failure.
- E3: If the spreadsheet structure is incompatible, the system requests mapping correction.

**Postconditions:**

- The spreadsheet is registered as a product data source.
- The initial synchronization result is recorded.

**Related Requirements:**

- FR-05.01, FR-05.04, FR-05.06, FR-05.07, FR-05.10, FR-05.11, FR-07.01

---

## UC-09: Configure External API Data Source

**Primary Actor:** Business Administrator

**Supporting Actors:** Sachi AI System, External Data Source

**Description:**

Allows a business administrator to configure an external API as a product data source.

**Preconditions:**

- The user is authenticated.
- The user has permission to manage data sources.
- The external API endpoint and required access credentials are available.

**Trigger:**

The administrator selects the external API integration option.

**Main Flow:**

1. The administrator opens product data source management.
2. The administrator selects external API integration.
3. The administrator provides the API endpoint and required configuration.
4. The administrator provides the required authentication information.
5. The system validates the configuration.
6. The system attempts to establish a connection with the external API.
7. The system retrieves a sample response.
8. The administrator maps the response fields to standardized product fields.
9. The system validates the mapping configuration.
10. The system saves the integration configuration.
11. The system performs the initial synchronization.
12. The system displays the synchronization result.

**Alternative Flows:**

- A1: The administrator updates API credentials or endpoint configuration.
- A2: The administrator changes field mappings.
- A3: The administrator tests the connection before saving the configuration.

**Exception Flows:**

- E1: If the endpoint is unreachable, the system reports a connection failure.
- E2: If authentication fails, the system rejects the configuration.
- E3: If the API response is incompatible with the mapping, the system reports the validation errors.

**Postconditions:**

- The API data source is configured successfully.
- The integration configuration is associated with the workspace.

**Related Requirements:**

- FR-05.01, FR-05.05, FR-05.06, FR-05.10, FR-05.11, FR-07.01

---

# 6. Product Catalog Management

## UC-10: Manage Product Catalog

**Primary Actor:** Business Administrator

**Supporting Actors:** Sachi AI System

**Description:**

Allows authorized users to create, view, update, and deactivate products in the workspace catalog.

**Preconditions:**

- The user is authenticated.
- The user has permission to manage product information.

**Trigger:**

The user opens product catalog management.

**Main Flow:**

1. The user opens the product catalog.
2. The system displays products belonging to the workspace.
3. The user selects a product or creates a new product.
4. The user provides or updates product information.
5. The user provides relevant specifications and attributes.
6. The user provides pricing and stock information where applicable.
7. The system validates the submitted information.
8. The system saves the product record.
9. The system confirms the operation.

**Alternative Flows:**

- A1: The user searches for a specific product.
- A2: The user updates only product specifications.
- A3: The user updates pricing or stock information independently.
- A4: The user deactivates an existing product.

**Exception Flows:**

- E1: If required product information is invalid, the system rejects the update.
- E2: If the product identifier conflicts with an existing record, the system reports the conflict.
- E3: If the user lacks permission, the system rejects the operation.

**Postconditions:**

- The product catalog reflects the successful operation.
- Product information remains associated with the correct workspace.

**Related Requirements:**

- FR-06.01 to FR-06.21

---

## UC-11: Synchronize Product Data

**Primary Actor:** Business Administrator / Sachi AI System

**Supporting Actors:** External Data Source

**Description:**

Synchronizes product information from configured external sources into the internal product catalog.

**Preconditions:**

- At least one product data source is configured.
- The data source is accessible.
- The workspace is active.

**Trigger:**

One of the following events occurs:

- A scheduled synchronization is due.
- An external source sends an update event.
- An authorized user initiates manual synchronization.

**Main Flow:**

1. The system identifies the data source requiring synchronization.
2. The system validates the source configuration and access.
3. The system retrieves the latest source data.
4. The system validates the incoming records.
5. The system identifies new, updated, and potentially removed records.
6. The system applies the configured field mappings and normalization rules.
7. The system identifies potential duplicate records.
8. The system resolves conflicting information according to configured source rules.
9. The system applies valid changes to the product catalog.
10. The system records the synchronization result.
11. The system updates the synchronization status.
12. The system makes successfully synchronized product information available to the AI capabilities.

**Alternative Flows:**

- A1: If no changes are detected, the system records a successful synchronization with no data changes.
- A2: If some records are invalid, the system processes valid records according to the configured partial-import policy and reports invalid records.
- A3: If an authorized user initiates synchronization manually, the system executes the same synchronization process.

**Exception Flows:**

- E1: If the external source is unavailable, the system records a failed synchronization.
- E2: If authentication fails, the system reports an integration authorization error.
- E3: If data processing fails, the system preserves the last successfully committed catalog state.
- E4: If a synchronization operation is interrupted, the system maintains a recoverable execution state.

**Postconditions:**

- The catalog reflects successfully committed source changes.
- Synchronization status and execution history are recorded.
- Failed operations do not corrupt previously committed catalog data.

**Related Requirements:**

- FR-07.01 to FR-07.17

---

# 7. Knowledge Base Management

## UC-12: Manage Business Knowledge Sources

**Primary Actor:** Business Administrator

**Supporting Actors:** Sachi AI System

**Description:**

Allows authorized business users to provide and manage business-specific knowledge sources used by the AI agent.

**Preconditions:**

- The user is authenticated.
- The user has permission to manage knowledge sources.

**Trigger:**

The administrator opens knowledge base management.

**Main Flow:**

1. The administrator opens the knowledge base page.
2. The system displays existing knowledge sources.
3. The administrator selects the option to add a knowledge source.
4. The administrator uploads a supported document.
5. The system validates the document format.
6. The system extracts the document content.
7. The system processes the content into searchable representations.
8. The system stores the processed knowledge and source metadata.
9. The system updates the knowledge processing status.
10. The system confirms successful processing.

**Alternative Flows:**

- A1: The administrator removes or deactivates an existing knowledge source.
- A2: The administrator replaces an existing document with updated content.
- A3: The administrator views the processing status of a knowledge source.

**Exception Flows:**

- E1: If the document format is unsupported, the system rejects the upload.
- E2: If document extraction fails, the system reports the processing error.
- E3: If knowledge processing fails, the system does not expose incomplete content as successfully indexed knowledge.

**Postconditions:**

- The knowledge source is stored and associated with the workspace.
- Successfully processed content is available for AI retrieval.

**Related Requirements:**

- FR-08.01 to FR-08.11

---

# 8. AI Sales Assistance

## UC-13: Search and Discover Products Through AI

**Primary Actor:** End Customer

**Supporting Actors:** Sachi AI System, WhatsApp Business Platform, LLM Provider

**Description:**

Allows customers to discover relevant products by describing their needs through WhatsApp conversations.

**Preconditions:**

- The business has an active AI agent.
- The WhatsApp integration is connected.
- The workspace has available product catalog information.

**Trigger:**

The customer sends a product-related inquiry through WhatsApp.

**Main Flow:**

1. The customer sends a product inquiry.
2. The WhatsApp Business Platform delivers the message to Sachi AI.
3. The system identifies the associated workspace.
4. The system identifies or creates the customer conversation.
5. The system retrieves the relevant conversation context.
6. The AI agent identifies the customer's intent and requirements.
7. The AI agent extracts relevant product preferences, specifications, and budget constraints.
8. The system searches the corresponding workspace product catalog.
9. The system retrieves relevant product information.
10. The AI agent evaluates matching products against customer requirements.
11. The AI agent generates a contextual response.
12. The system sends the response through WhatsApp.
13. The system records the outgoing message.

**Alternative Flows:**

- A1: If customer requirements are incomplete, the AI agent asks follow-up questions.
- A2: If multiple products match, the AI agent presents relevant alternatives.
- A3: If no suitable products are found, the AI agent communicates the result and may offer human assistance.
- A4: If the customer changes their requirements, the AI agent updates the search context.

**Exception Flows:**

- E1: If the product catalog is unavailable, the AI agent informs the customer that product information cannot currently be verified.
- E2: If AI processing fails, the system applies the configured fallback behavior.
- E3: If the WhatsApp integration fails, the system records the delivery failure.

**Postconditions:**

- The customer receives a relevant response or an appropriate fallback.
- The conversation history is updated.
- Product recommendations are based on the correct workspace catalog.

**Related Requirements:**

- FR-04.06 to FR-04.15
- FR-06.12 to FR-06.21
- FR-09.01 to FR-09.16
- FR-12.01 to FR-12.14

---

## UC-14: Compare Products

**Primary Actor:** End Customer

**Supporting Actors:** Sachi AI System, LLM Provider

**Description:**

Allows customers to compare multiple products based on their specifications, pricing, and availability.

**Preconditions:**

- The AI agent is active.
- Relevant product information is available in the workspace catalog.
- A customer conversation exists.

**Trigger:**

The customer asks the AI agent to compare products.

**Main Flow:**

1. The customer requests a product comparison.
2. The AI agent identifies the products being compared.
3. The system retrieves the corresponding product records.
4. The system retrieves relevant specifications, pricing, and stock information.
5. The AI agent identifies comparable attributes.
6. The AI agent generates a structured comparison.
7. The AI agent explains the differences between the products.
8. The system sends the comparison through WhatsApp.
9. The system records the outgoing message.

**Alternative Flows:**

- A1: If the customer does not specify the products, the AI agent asks which products should be compared.
- A2: If a specification is unavailable for one product, the AI agent identifies it as unavailable rather than assuming a value.
- A3: If more suitable alternatives exist, the AI agent may suggest additional products.

**Exception Flows:**

- E1: If a product cannot be found, the AI agent informs the customer.
- E2: If reliable product information is unavailable, the AI agent communicates the limitation.

**Postconditions:**

- The customer receives a comparison based on available product information.
- The conversation history is updated.

**Related Requirements:**

- FR-09.06 to FR-09.16

---

# 9. AI Customer Support

## UC-15: Handle Customer Support Inquiry

**Primary Actor:** End Customer

**Supporting Actors:** Sachi AI System, LLM Provider

**Description:**

Allows customers to receive automated support for common product and business-related inquiries.

**Preconditions:**

- The business has an active AI agent.
- The WhatsApp integration is connected.
- Relevant business knowledge or product information is available.

**Trigger:**

The customer sends a support-related inquiry.

**Main Flow:**

1. The customer sends a support inquiry.
2. The system receives and identifies the incoming message.
3. The AI agent retrieves relevant conversation context.
4. The AI agent classifies the inquiry.
5. The system retrieves relevant product information or business knowledge.
6. The AI agent evaluates whether the retrieved information is sufficient.
7. The AI agent generates an appropriate response.
8. The system sends the response through WhatsApp.
9. The system records the outgoing message.

**Alternative Flows:**

- A1: If the inquiry requires clarification, the AI agent asks a follow-up question.
- A2: If the inquiry concerns a product, the system retrieves the corresponding catalog information.
- A3: If the inquiry concerns warranty or business policy, the system retrieves relevant knowledge sources.
- A4: If the available information is insufficient, the AI agent offers human assistance.

**Exception Flows:**

- E1: If the knowledge base is unavailable, the AI agent does not fabricate business policy information.
- E2: If AI processing fails, the system applies the configured fallback behavior.
- E3: If the inquiry cannot be classified reliably, the system may escalate the conversation.

**Postconditions:**

- The customer receives an appropriate support response or escalation.
- The conversation history is updated.

**Related Requirements:**

- FR-08.12 to FR-08.15
- FR-10.01 to FR-10.12
- FR-12.01 to FR-12.14

---

# 10. Human Handoff and Unified Inbox

## UC-16: Escalate Conversation to Human Agent

**Primary Actor:** End Customer / Sachi AI System

**Supporting Actors:** Customer Service Agent, Sales Representative

**Description:**

Transfers a customer conversation from autonomous AI handling to human handling when human assistance is required.

**Preconditions:**

- An existing customer conversation is being handled by AI.
- The workspace has an available human support process.

**Trigger:**

One of the following occurs:

- The customer explicitly requests a human agent.
- The AI agent determines that human assistance is required.
- A supported business rule triggers escalation.

**Main Flow:**

1. The AI agent identifies an escalation condition.
2. The system validates the current conversation state.
3. The system creates a handoff request.
4. The system transitions the conversation to a pending human handoff state.
5. The system prevents further autonomous AI responses while human takeover is pending.
6. The system places the conversation in the human support inbox.
7. The system makes the conversation history available to authorized agents.
8. The system notifies or exposes the conversation to the relevant support queue.
9. The conversation becomes available for human assignment.

**Alternative Flows:**

- A1: The customer explicitly requests human assistance.
- A2: The AI agent escalates due to insufficient product or business information.
- A3: The AI agent escalates due to an unsupported inquiry category.

**Exception Flows:**

- E1: If the handoff operation fails, the system records the failure and applies the configured fallback behavior.
- E2: If the workspace has no eligible human agents, the system keeps the conversation in a pending state and informs the customer appropriately.
- E3: If the conversation is already under human control, the system prevents duplicate handoff operations.

**Postconditions:**

- The conversation is marked as requiring human assistance.
- Autonomous AI responses are suspended according to the handoff state.
- The conversation is available in the human support inbox.

**Related Requirements:**

- FR-10.09 to FR-10.12
- FR-11.01 to FR-11.11
- FR-12.03 to FR-12.05

---

## UC-17: Handle Customer Conversation Through Unified Inbox

**Primary Actor:** Customer Service Agent / Sales Representative

**Supporting Actors:** Sachi AI System, WhatsApp Business Platform

**Description:**

Allows human agents to review, manage, and respond to customer conversations through the unified inbox.

**Preconditions:**

- The agent is authenticated.
- The agent has permission to access the workspace inbox.
- At least one conversation is available.

**Trigger:**

The agent opens the unified inbox.

**Main Flow:**

1. The agent opens the unified inbox.
2. The system displays conversations accessible to the agent.
3. The agent selects a conversation.
4. The system displays customer information and conversation history.
5. The agent reviews the conversation.
6. The agent takes ownership of the conversation if it is not already assigned.
7. The system transitions the conversation into human-handled mode.
8. The agent writes a response.
9. The agent sends the response.
10. The system validates the agent's permission and conversation state.
11. The system sends the message through WhatsApp.
12. The system records the outgoing message and sender information.
13. The system updates the conversation state where appropriate.

**Alternative Flows:**

- A1: The agent filters conversations by status or assignment.
- A2: The agent assigns the conversation to another eligible workspace member.
- A3: The agent reviews previous messages without sending a response.
- A4: The agent resolves the conversation after completing the interaction.
- A5: The agent reopens a previously resolved conversation when additional assistance is required.

**Exception Flows:**

- E1: If the agent does not have access to the conversation, the system rejects the operation.
- E2: If the WhatsApp message delivery fails, the system records the failed delivery status.
- E3: If another agent has already taken ownership, the system applies the conversation assignment rules.
- E4: If the conversation is no longer eligible for human handling, the system prevents an invalid state transition.

**Postconditions:**

- The conversation and its messages reflect the human agent's actions.
- Conversation ownership and status are updated.
- All successful outgoing messages are associated with the responsible agent.

**Related Requirements:**

- FR-11.01 to FR-11.19
- FR-12.01 to FR-12.14

---

## UC-18: Return Conversation to AI Handling

**Primary Actor:** Customer Service Agent / Sales Representative

**Supporting Actors:** Sachi AI System

**Description:**

Allows an authorized human agent to return a conversation to autonomous AI handling after human assistance is completed.

**Preconditions:**

- The agent is authenticated.
- The agent has permission to manage the conversation.
- The conversation is currently under human handling.

**Trigger:**

The agent selects the option to return the conversation to AI handling.

**Main Flow:**

1. The agent opens the conversation.
2. The agent reviews the current conversation status.
3. The agent selects the return-to-AI option.
4. The system validates the agent's permission.
5. The system verifies that the conversation is eligible for AI handling.
6. The system updates the conversation handling mode.
7. The system clears or updates the human ownership information according to the assignment policy.
8. The system resumes autonomous AI processing.
9. The system confirms the successful transition.

**Alternative Flows:**

- A1: The agent adds internal notes before returning the conversation to AI.
- A2: The agent resolves the conversation instead of returning it to AI.

**Exception Flows:**

- E1: If the AI agent is inactive, the system rejects the transition or applies a defined fallback policy.
- E2: If the conversation is already in AI handling mode, the system does not perform a duplicate transition.
- E3: If the agent lacks the required permission, the system rejects the operation.

**Postconditions:**

- The conversation is returned to AI handling.
- The conversation history is preserved.
- The system can process subsequent customer messages autonomously.

**Related Requirements:**

- FR-11.20 to FR-11.23
- FR-12.03 to FR-12.14

---

# 11. Use Case Dependencies

The following table describes important dependencies between use cases.

| Use Case | Depends On |
|---|---|
| UC-01 Register Business | Authentication and account services |
| UC-02 Create Business Workspace | UC-01 |
| UC-03 Manage Workspace Members | UC-02 |
| UC-04 Configure AI Agent | UC-02 |
| UC-05 Activate AI Agent | UC-04, UC-06 |
| UC-06 Connect WhatsApp Business Account | UC-02 |
| UC-07 Import Product Catalog from File | UC-02 |
| UC-08 Connect Online Spreadsheet | UC-02 |
| UC-09 Configure External API Data Source | UC-02 |
| UC-10 Manage Product Catalog | UC-02 |
| UC-11 Synchronize Product Data | UC-07, UC-08, UC-09 |
| UC-12 Manage Business Knowledge Sources | UC-02 |
| UC-13 Search and Discover Products Through AI | UC-05, UC-06, UC-10 |
| UC-14 Compare Products | UC-13 |
| UC-15 Handle Customer Support Inquiry | UC-05, UC-06, UC-12 |
| UC-16 Escalate Conversation to Human Agent | UC-13, UC-15 |
| UC-17 Handle Customer Conversation Through Unified Inbox | UC-16 |
| UC-18 Return Conversation to AI Handling | UC-17 |

---

# 12. Use Case to Functional Requirement Traceability

| Use Case | Related Functional Requirements |
|---|---|
| UC-01 | FR-02 |
| UC-02 | FR-01 |
| UC-03 | FR-02 |
| UC-04 | FR-03 |
| UC-05 | FR-03 |
| UC-06 | FR-04 |
| UC-07 | FR-05 |
| UC-08 | FR-05, FR-07 |
| UC-09 | FR-05, FR-07 |
| UC-10 | FR-06 |
| UC-11 | FR-07 |
| UC-12 | FR-08 |
| UC-13 | FR-04, FR-06, FR-09, FR-12 |
| UC-14 | FR-09 |
| UC-15 | FR-04, FR-08, FR-10, FR-12 |
| UC-16 | FR-10, FR-11, FR-12 |
| UC-17 | FR-11, FR-12 |
| UC-18 | FR-11, FR-12 |

---

# 13. Open Questions and Future Decisions

The following topics require clarification during system design and product discovery.

### 13.1 Business and Workspace

1. Can one user belong to multiple workspaces?
2. Can a business have multiple workspace owners?
3. Can a business create multiple workspaces under one account?

### 13.2 Product Data Management

4. How should product identity be resolved across multiple external data sources?
5. How should conflicting prices and stock information be handled?
6. Should product imports support full replacement, incremental updates, or both?
7. How should product variants be represented?

### 13.3 AI Behavior

8. Should the AI agent be allowed to recommend products with unavailable stock?
9. How should the system handle low-confidence AI responses?
10. Should customers be able to request a human agent at any point in a conversation?

### 13.4 Human Handoff

11. Should conversations be assigned automatically or manually?
12. Can multiple agents participate in one conversation?
13. Should the AI agent be allowed to resume a conversation automatically after a period of inactivity?
14. What should happen when no human agent is available?

### 13.5 Conversation Management

15. What conditions determine whether a conversation is resolved?
16. Should resolved conversations automatically reopen when a customer sends a new message?
17. How long should conversation history be retained?

These decisions should be resolved before implementing the corresponding business workflows and domain behaviors.

---

## 14. Document Maintenance

This document should evolve as product requirements and system design decisions become more detailed.

Changes to use cases should be evaluated against:

- Product Requirements Document (PRD).
- Functional Requirements.
- Non-Functional Requirements.
- System Workflows.
- Domain Model.
- Architecture Decisions.
- API Contracts.
- Implementation Issues.

All use case identifiers should remain stable once referenced by workflows, test scenarios, or implementation tasks.