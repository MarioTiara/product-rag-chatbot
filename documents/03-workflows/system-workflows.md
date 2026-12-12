# Sachi AI — System Workflows

**Status:** Draft  
**Version:** 1.0  
**Last Updated:** 2026-12-12

## 1. Introduction

This document describes the primary business and system workflows of Sachi AI.

It defines how users, external systems, and internal components interact to complete the core operations of the platform.

The workflows serve as a bridge between the product requirements and the system design. They will be used as references when defining the domain model, system architecture, and implementation plan.

### 1.1 Objectives

The objectives of this document are to:

- Define the end-to-end workflows of Sachi AI.
- Describe interactions between users, internal services, and external systems.
- Identify important decisions and alternative process paths.
- Clarify how product data becomes available to AI agents.
- Define how AI conversations are handled and transferred to human agents.
- Establish workflow boundaries before designing the technical architecture.

### 1.2 Scope

This document covers the following workflows:

| ID | Workflow | Description |
|---|---|---|
| WF-01 | Business Onboarding and Agent Activation | Setting up a business workspace and activating its AI agent. |
| WF-02 | Product Data Ingestion and Synchronization | Importing, processing, and synchronizing product data. |
| WF-03 | AI Customer Interaction | Handling customer inquiries through the AI agent. |
| WF-04 | Human Handoff and Conversation Resolution | Transferring AI conversations to human agents. |
| WF-05 | Data Synchronization Failure and Recovery | Detecting and recovering from product data synchronization failures. |

---

## 2. WF-01 — Business Onboarding and Agent Activation

### 2.1 Description

This workflow describes how a business joins Sachi AI, creates its workspace, configures its AI agent, connects its WhatsApp account, and activates the agent.

### 2.2 Actors

- Business Owner
- Business Administrator
- Sachi AI Platform
- WhatsApp Business Platform

### 2.3 Preconditions

- The user can access Sachi AI.
- The business has the necessary information to create a workspace.
- The business has access to a WhatsApp Business account.

### 2.4 Main Workflow

1. Business Owner registers an account.
2. Sachi AI validates the registration information.
3. Sachi AI creates the user's account.
4. Business Owner creates a business workspace.
5. Sachi AI associates the workspace with the business owner.
6. Business Owner configures the AI agent:
   - Agent name and identity.
   - Business-specific instructions.
   - Communication behavior.
   - Relevant business context.
7. Business Owner connects a WhatsApp Business account.
8. Sachi AI initiates the WhatsApp integration process.
9. WhatsApp Business Platform validates and authorizes the connection.
10. Sachi AI stores the connection configuration securely.
11. Business Owner provides product data and business knowledge sources.
12. Sachi AI processes the initial data.
13. Sachi AI validates whether the required setup is complete.
14. Business Owner activates the AI agent.
15. Sachi AI marks the agent as active and ready to handle customer conversations.

### 2.5 Alternative Flows

**A1 — WhatsApp Connection Is Not Completed**

- The WhatsApp authorization process is unsuccessful or incomplete.
- Sachi AI displays the connection status.
- Business Owner can retry the connection process.
- The AI agent remains inactive until the required connection is completed.

**A2 — Product Data Is Not Ready**

- Business Owner has not provided product data.
- Sachi AI indicates that the product catalog is not ready.
- Business Owner can continue configuring the workspace.
- Agent activation remains subject to the minimum activation requirements.

**A3 — Business Configuration Is Updated**

- Business Owner changes the agent configuration.
- Sachi AI validates and saves the updated configuration.
- The updated configuration becomes available to the agent according to the configuration activation process.

### 2.6 Postconditions

- A business workspace exists.
- The workspace has an associated owner.
- AI agent configuration is stored.
- WhatsApp integration is connected, if successfully completed.
- Product and knowledge sources are configured, if provided.
- The AI agent can be activated when the required conditions are satisfied.

---

## 3. WF-02 — Product Data Ingestion and Synchronization

### 3.1 Description

This workflow describes how a business provides product data to Sachi AI and how the platform processes, normalizes, stores, and synchronizes that data for AI consumption.

Sachi AI supports multiple product data sources:

- CSV and Excel file uploads.
- Google Sheets.
- Microsoft Excel Online.
- External APIs.

### 3.2 Actors

- Business Owner
- Business Administrator
- Sachi AI Platform
- External Data Source

### 3.3 Preconditions

- A business workspace exists.
- The user has permission to manage product data.
- The business has access to its product data source.

### 3.4 Main Workflow

**Step 1 — Configure Data Source**

1. Business Administrator opens product data management.
2. Business Administrator selects a data source type.
3. Sachi AI displays the required configuration fields.
4. Business Administrator provides the source data or connection credentials.
5. Sachi AI validates the source configuration.

**Step 2 — Retrieve Product Data**

6. Sachi AI retrieves product data from the configured source.
7. The platform creates a data ingestion job.
8. Retrieved records are temporarily processed for validation.

**Step 3 — Validate and Normalize Data**

9. Sachi AI validates the incoming records.
10. The platform maps source fields to the internal product data structure.
11. The platform normalizes relevant product information, including:
    - Product name.
    - Product identifier.
    - Brand and category.
    - Description.
    - Technical specifications.
    - Price.
    - Stock or availability.
12. Invalid or incomplete records are identified.
13. Valid records continue to the next processing stage.
14. Invalid records are reported with relevant validation errors.

**Step 4 — Store Product Data**

15. Sachi AI identifies whether each record represents a new or existing product.
16. The platform creates or updates the corresponding product data.
17. The platform records source and synchronization metadata.
18. The platform updates the ingestion job status.

**Step 5 — Make Data Available to AI**

19. Sachi AI updates the searchable product catalog.
20. Relevant product information is made available to the AI retrieval process.
21. Sachi AI updates the data source synchronization status.
22. Business Administrator can review the processing result.

### 3.5 Synchronization Strategies

Different data sources require different synchronization mechanisms.

| Data Source | Synchronization Strategy |
|---|---|
| CSV / Excel | Manual upload and re-import. |
| Google Sheets | Change notifications or scheduled synchronization, depending on integration capabilities. |
| Excel Online | Change notifications or scheduled synchronization, depending on integration capabilities. |
| External API | Webhooks or scheduled polling, depending on API capabilities. |

The platform should use the most suitable synchronization mechanism supported by each source.

Real-time synchronization is not guaranteed for every integration.

### 3.6 Alternative Flows

**A1 — Invalid Product Records**

- Sachi AI detects invalid or incomplete records.
- The platform excludes or marks affected records according to validation rules.
- Valid records can continue processing.
- Business Administrator can review and correct invalid records.

**A2 — Existing Product Is Updated**

- Sachi AI identifies an existing product using the configured source identity or matching rules.
- The platform updates the existing product instead of creating a duplicate.
- Updated product information becomes available to AI after processing.

**A3 — No Changes Detected**

- Sachi AI retrieves data from the source.
- The platform detects that no relevant data has changed.
- No unnecessary product updates are performed.
- The synchronization job is marked as completed.

**A4 — Source Connection Is Unavailable**

- Sachi AI cannot retrieve data from the source.
- The synchronization job is marked as failed.
- The platform records the error.
- Existing successfully processed product data remains available.
- Business Administrator can retry synchronization.

### 3.7 Postconditions

- Product records are validated and processed.
- Valid product information is stored in the business workspace.
- Searchable product information is updated.
- Synchronization status and errors are recorded.
- The AI agent can retrieve the latest successfully processed product information.

---

## 4. WF-03 — AI Customer Interaction

### 4.1 Description

This workflow describes how Sachi AI handles incoming customer messages through WhatsApp.

The AI agent identifies customer intent, retrieves relevant product or business information, and generates a response based on the available data.

The workflow supports two primary interaction types:

- AI Sales Assistance.
- AI Customer Support.

### 4.2 Actors

- End Customer
- Sachi AI Platform
- AI Agent
- WhatsApp Business Platform
- Product Catalog
- Business Knowledge Base

### 4.3 Preconditions

- A business workspace exists.
- The AI agent is active.
- WhatsApp integration is operational.
- Relevant product or business information is available.

### 4.4 Main Workflow

**Step 1 — Receive Customer Message**

1. Customer sends a WhatsApp message to the business.
2. WhatsApp Business Platform forwards the incoming message to Sachi AI.
3. Sachi AI validates the incoming webhook event.
4. Sachi AI identifies the associated WhatsApp account and business workspace.
5. The platform identifies or creates the corresponding customer conversation.
6. The incoming message is stored in the conversation history.

**Step 2 — Determine Conversation Handling Mode**

7. Sachi AI checks the current conversation handling status.
8. If the conversation is assigned to a human agent, the message is routed to the human-handling workflow.
9. Otherwise, the message continues to AI processing.

**Step 3 — Understand Customer Intent**

10. The AI agent retrieves relevant conversation context.
11. The AI agent analyzes the customer's message.
12. The AI agent identifies the customer's intent.

Possible intents include:

- Product discovery.
- Product recommendation.
- Product comparison.
- Product specification inquiry.
- Price inquiry.
- Stock availability inquiry.
- Warranty or policy inquiry.
- General business support.
- Request to speak with a human agent.

**Step 4 — Retrieve Relevant Information**

13. The AI agent determines which information sources are required.
14. For product-related inquiries, the agent searches the product catalog.
15. For business-related inquiries, the agent retrieves relevant knowledge base information.
16. The platform returns relevant results.
17. The AI agent evaluates whether the retrieved information is sufficient to answer the inquiry.

**Step 5 — Generate Response**

18. If sufficient information is available, the AI agent generates a response based on the retrieved data.
19. The response is validated against relevant business instructions and data constraints.
20. Sachi AI sends the response through WhatsApp Business Platform.
21. The outgoing message is recorded in the conversation history.

**Step 6 — Continue Conversation**

22. Customer receives the response.
23. Customer may send another message.
24. Sachi AI continues the interaction using the existing conversation context.

### 4.5 Alternative Flows

**A1 — Product Recommendation**

- The customer describes a product requirement or intended usage.
- The AI agent identifies relevant criteria, such as budget, specifications, or intended use.
- The agent searches for matching products.
- The agent recommends relevant products with supporting information.

**A2 — Product Comparison**

- The customer asks to compare multiple products.
- The AI agent retrieves the relevant product information.
- The agent compares their specifications and relevant attributes.
- The agent explains the differences based on available information.

**A3 — Insufficient Information**

- The AI agent cannot find sufficient information to answer accurately.
- The agent may ask the customer for clarification.
- If the inquiry remains unresolved, the conversation is escalated to a human agent.

**A4 — Customer Requests Human Assistance**

- The customer explicitly requests a human agent.
- Sachi AI initiates the human handoff workflow.
- AI-generated replies are suspended according to the handoff state.

**A5 — Price or Stock Information Is Unavailable or Stale**

- The AI agent detects that price or stock information cannot be verified as sufficiently current.
- The agent does not present the information as confirmed.
- The agent explains the limitation or escalates the inquiry when necessary.

**A6 — AI Agent Cannot Process the Message**

- The AI agent encounters an unexpected processing error.
- The platform records the error.
- The customer receives an appropriate fallback response if possible.
- The conversation can be escalated when automated handling is unavailable.

### 4.6 Postconditions

- The incoming message is recorded.
- Customer intent is identified when possible.
- Relevant business information is retrieved when available.
- An AI response is sent, or the conversation is escalated.
- Conversation history is maintained.

---

## 5. WF-04 — Human Handoff and Conversation Resolution

### 5.1 Description

This workflow describes how Sachi AI transfers a conversation from AI handling to a human agent and how the agent manages the conversation until it is resolved.

It also defines how a conversation can return to AI handling.

### 5.2 Actors

- End Customer
- AI Agent
- Customer Service Agent
- Business Administrator
- Sachi AI Platform

### 5.3 Preconditions

- A customer conversation exists.
- The business has configured its human-handling process.
- At least one authorized human agent can access the conversation inbox.

### 5.4 Main Workflow

**Step 1 — Identify Handoff Requirement**

1. The AI agent processes a customer message.
2. The AI agent identifies that human assistance is required.

Possible reasons include:

- Customer explicitly requests a human agent.
- AI confidence or available information is insufficient.
- The inquiry requires human judgment.
- The customer has an unresolved issue.
- A business-defined escalation rule is triggered.

**Step 2 — Initiate Handoff**

3. Sachi AI changes the conversation handling mode to human.
4. The platform suspends automated AI responses for that conversation.
5. The platform records the handoff reason.
6. The conversation is added to the human inbox.
7. The platform notifies or makes the conversation visible to authorized agents.

**Step 3 — Agent Takes Over**

8. Customer Service Agent opens the conversation.
9. The agent reviews the conversation history and relevant context.
10. The agent takes ownership of the conversation or accepts an existing assignment.
11. The conversation status is updated accordingly.

**Step 4 — Human Handles Conversation**

12. Customer Service Agent sends a response to the customer.
13. Sachi AI forwards the response through WhatsApp Business Platform.
14. The platform records the outgoing message.
15. Customer Service Agent continues handling the conversation as necessary.

**Step 5 — Resolve or Return to AI**

16. Customer Service Agent determines whether the customer's issue has been resolved.
17. If resolved, the agent marks the conversation as resolved.
18. If further automated assistance is appropriate, the agent may return the conversation to AI handling.
19. Sachi AI updates the conversation handling mode and status.
20. AI processing resumes only after the conversation is explicitly returned to AI handling.

### 5.5 Alternative Flows

**A1 — No Agent Is Available**

- The conversation enters the human inbox.
- No agent accepts the conversation immediately.
- The platform keeps the conversation pending.
- The customer receives an appropriate acknowledgment when configured.
- The conversation remains available for an authorized agent.

**A2 — Conversation Is Already Assigned**

- An authorized agent opens a conversation assigned to another agent.
- The platform applies the configured reassignment or ownership rules.
- The conversation ownership is updated only when the operation is permitted.

**A3 — Agent Cannot Resolve the Inquiry**

- The agent determines that additional information or internal assistance is required.
- The conversation remains under human handling.
- The agent can continue handling it or follow the business escalation process.

**A4 — Customer Sends Another Message After Resolution**

- A new customer message arrives.
- Sachi AI checks the conversation status.
- The platform applies the configured conversation reopening rules.
- The message is routed to the appropriate handling mode.

**A5 — Agent Returns Conversation to AI**

- The agent explicitly selects the return-to-AI action.
- Sachi AI updates the handling mode.
- The platform makes the conversation context available to the AI agent.
- AI handling resumes for subsequent messages.

### 5.6 Postconditions

- The handoff reason is recorded.
- The conversation is available in the human inbox.
- AI responses are suspended during human handling.
- Human responses are recorded.
- The conversation is resolved or explicitly returned to AI handling.

---

## 6. WF-05 — Data Synchronization Failure and Recovery

### 6.1 Description

This workflow describes how Sachi AI handles failures during product data synchronization while maintaining the availability and integrity of previously processed product information.

### 6.2 Actors

- Business Administrator
- Sachi AI Platform
- External Data Source

### 6.3 Preconditions

- A business workspace has a configured product data source.
- At least one synchronization process has been initiated.

### 6.4 Main Workflow

1. Sachi AI starts a synchronization job.
2. The platform attempts to retrieve data from the external source.
3. The platform detects a synchronization failure.
4. Sachi AI records the failure details.
5. The synchronization job is marked as failed or partially completed, depending on the processing result.
6. The platform preserves previously committed valid product data.
7. The platform updates the data source status.
8. Business Administrator can view the failure details.
9. Business Administrator can resolve the source issue or retry synchronization.
10. Sachi AI starts a new synchronization attempt.
11. The platform retrieves and processes the source data.
12. If successful, the synchronization status is updated to completed.
13. The searchable product catalog is updated with successfully processed data.

### 6.5 Alternative Flows

**A1 — Temporary External Service Failure**

- The external data source is temporarily unavailable.
- Sachi AI may retry according to the configured retry policy.
- If retries are exhausted, the job is marked as failed.
- Existing product data remains available.

**A2 — Invalid Source Credentials**

- The external source rejects the connection.
- Sachi AI records the authentication failure.
- Business Administrator is notified that the source credentials require attention.
- Synchronization can resume after the credentials are corrected.

**A3 — Partial Data Processing Failure**

- Some records are processed successfully while others fail validation.
- Sachi AI records the affected records and errors.
- Successfully processed records can be committed according to the ingestion consistency policy.
- Business Administrator can review and correct the affected records.

**A4 — Recovery After Source Changes**

- Business Administrator corrects the source data or configuration.
- A new synchronization is initiated.
- Sachi AI processes the updated data.
- The platform updates the catalog after successful processing.

### 6.6 Postconditions

- Synchronization failures are recorded.
- Previously committed valid product data remains available.
- Business Administrators can identify and resolve synchronization issues.
- Successfully recovered data becomes available to AI retrieval.

---

## 7. Cross-Workflow Rules

The following rules apply across multiple workflows.

### 7.1 Business Data Isolation

- Every business workspace must operate with isolated business data.
- Customer conversations must be associated with the correct business workspace.
- AI retrieval must only access data belonging to the associated workspace.

### 7.2 Product Data Consistency

- Product information must be associated with its originating business workspace.
- Product identity and duplicate handling must follow defined matching rules.
- Failed synchronization must not corrupt previously committed valid product data.
- Price and stock information must not be presented as verified when freshness cannot be established.

### 7.3 Conversation Handling

- A conversation must have a clearly defined handling mode.
- AI and human agents must not send conflicting responses simultaneously.
- Human takeover must suspend AI-generated responses for the affected conversation.
- Returning a conversation to AI handling must be an explicit operation.

### 7.4 AI Response Grounding

- AI responses involving product specifications must be based on available product information.
- Price and stock claims must be based on sufficiently reliable data.
- When relevant information is unavailable, the AI agent must ask for clarification, communicate the limitation, or escalate the conversation.

### 7.5 Failure Handling

- External integration failures must be recorded.
- Failures in one business workspace must not affect other workspaces.
- Existing valid data should remain available when a synchronization process fails.
- Customer-facing operations should degrade gracefully when external services are unavailable.

---

## 8. Workflow Dependencies

The following table describes dependencies between the workflows.

| Workflow | Depends On | Description |
|---|---|---|
| WF-01 | Account and workspace management | Establishes the business environment and agent configuration. |
| WF-02 | WF-01 | Requires an existing business workspace. |
| WF-03 | WF-01, WF-02 | Requires an active agent and relevant business information. |
| WF-04 | WF-03 | Handles conversations that require human intervention. |
| WF-05 | WF-02 | Handles failures in product data synchronization. |

---

## 9. Related Use Cases

| Workflow | Related Use Cases |
|---|---|
| WF-01 | UC-01, UC-02, UC-03, UC-04, UC-05, UC-06 |
| WF-02 | UC-07, UC-08, UC-09, UC-10, UC-11 |
| WF-03 | UC-13, UC-14, UC-15 |
| WF-04 | UC-16, UC-17, UC-18 |
| WF-05 | UC-11 |

---

## 10. Open Questions

The following decisions require further clarification before finalizing the domain model and architecture.

### 10.1 Workspace and Onboarding

- Can one user belong to multiple business workspaces?
- Is WhatsApp connection mandatory before agent activation?
- What are the minimum requirements for activating an AI agent?

### 10.2 Product Data Management

- How should Sachi AI identify the same product across multiple data sources?
- What happens when two sources provide conflicting product information?
- Should product specifications be stored as flexible attributes?
- How should product variants be represented?
- How should price and stock freshness be evaluated?

### 10.3 AI Customer Interaction

- How should AI confidence and escalation thresholds be defined?
- Should AI be allowed to answer when only partial product information is available?
- How should the platform handle unsupported customer requests?
- What conversation context should be retained and supplied to the AI agent?

### 10.4 Human Handoff

- Should conversations be assigned automatically or manually?
- Can multiple agents participate in the same conversation?
- What happens when no agent is available?
- Should conversations automatically return to AI after a period of inactivity?
- What are the rules for reopening resolved conversations?

### 10.5 Data Synchronization

- What synchronization frequency should be supported for each source?
- How should the platform handle deleted products in external sources?
- Should failed records be retried individually or through a complete synchronization job?
- What consistency guarantees should apply to partially successful synchronization jobs?

---

## 11. Next Steps

After reviewing and validating these workflows, the next design activities are:

1. Resolve workflow-related open questions that affect core business behavior.
2. Define the domain model and its business rules.
3. Identify bounded contexts and their responsibilities.
4. Define the high-level system architecture.
5. Define data contracts and integration boundaries.

