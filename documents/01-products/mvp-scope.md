# Sachi AI — MVP Scope

## 1. MVP Overview

The Sachi AI MVP aims to deliver an AI-powered customer engagement platform for technology retailers and distributors.

The initial release focuses on two primary capabilities:

1. AI Sales Assistant.
2. AI Customer Support Agent.

Customers interact with the AI agent through WhatsApp, while businesses manage their product data, AI configuration, and customer conversations through the Sachi AI dashboard.

The MVP will use a multi-tenant SaaS model and support human intervention through a unified inbox.

## 2. MVP Objectives

The MVP aims to validate whether Sachi AI can:

- Help customers discover relevant technology products.
- Provide accurate product information and recommendations.
- Automate repetitive customer support inquiries.
- Reduce the need for human intervention in routine conversations.
- Enable human agents to take over conversations when necessary.
- Support business product data from multiple sources.

## 3. In-Scope Features

### 3.1 Business Workspace

- Business registration and authentication.
- Independent business workspace.
- Basic user and role management.
- Business profile configuration.

### 3.2 AI Agent Management

- Configure AI agent name and basic personality.
- Configure business-specific instructions.
- Activate and deactivate the AI agent.
- Configure basic human escalation behavior.

### 3.3 WhatsApp Integration

- Connect a business WhatsApp account through the supported WhatsApp Business Platform integration.
- Receive customer messages.
- Send AI-generated responses.
- Associate conversations with the correct business.

### 3.4 Product Data Integration

The MVP product data strategy supports three integration approaches.

**File Upload**
- CSV import.
- Excel (.xlsx) import.
- Product data validation.
- Product catalog creation and updates.

**Online Spreadsheet Integration**
- Google Sheets integration.
- Microsoft Excel Online integration.
- Retrieve product information from connected spreadsheets.
- Detect and synchronize data changes through supported mechanisms.

**External API Integration**
- Standardized REST API integration.
- Product data retrieval.
- Product catalog synchronization.
- Basic integration error handling.

Implementation should be prioritized by integration complexity and customer validation. Custom connectors for individual POS and ERP vendors are not required for the initial release.

### 3.5 Product Catalog Management

- View product catalog.
- Manage basic product information.
- Search products.
- Update product records.
- Store structured product attributes.
- Manage product pricing and availability information.

### 3.6 Knowledge Base

- Add business knowledge.
- Upload supported knowledge documents.
- Process and retrieve relevant knowledge.
- Separate knowledge between business workspaces.

### 3.7 AI Sales Assistant

- Understand customer requirements.
- Search products based on customer needs.
- Recommend relevant products.
- Provide budget-based recommendations.
- Explain product specifications.
- Compare products.

### 3.8 AI Customer Support

- Answer common product inquiries.
- Answer pricing and availability questions using reliable product data.
- Answer supported warranty and business policy inquiries.
- Handle frequently asked questions.
- Escalate unresolved inquiries.

### 3.9 Unified Inbox

- View incoming customer conversations.
- View conversation history.
- Take over AI-handled conversations.
- Reply as a human agent.
- Assign conversations to agents.
- Manage conversation status.
- Return conversations to AI handling.

### 3.10 Conversation Management

- Store conversation history.
- Track conversation ownership.
- Track AI and human handling status.
- Associate conversations with the correct business.

## 4. Out-of-Scope Features

The following capabilities are excluded from the initial MVP:

### Sales and Commerce

- Shopping cart.
- Checkout and payment processing.
- Automated order placement.
- Order fulfillment management.
- Automated refund processing.

### Customer Engagement

- Instagram integration.
- Facebook Messenger integration.
- Website live chat integration.
- Multi-channel unified messaging.

### Business Management

- Full CRM functionality.
- Complete ERP integration.
- Full POS replacement.
- Advanced inventory management.
- Advanced sales forecasting.

### AI Capabilities

- Voice-based AI agents.
- Autonomous purchasing.
- Complex multi-agent orchestration.
- Advanced marketing campaign automation.
- Custom model training for individual businesses.

### Analytics

- Advanced business intelligence.
- Predictive sales analytics.
- Advanced customer behavior analytics.

## 5. MVP User Journeys

### Journey A: Business Onboarding

1. Business creates an account.
2. Business configures its workspace.
3. Business connects WhatsApp.
4. Business provides product information.
5. Business configures its AI agent.
6. Business activates the AI agent.

### Journey B: Customer Product Discovery

1. Customer sends a message through WhatsApp.
2. AI understands customer needs and budget.
3. AI searches the product catalog.
4. AI recommends relevant products.
5. AI explains and compares product options.
6. Customer receives recommendations.

### Journey C: Customer Support

1. Customer sends a support inquiry.
2. AI retrieves relevant product or business information.
3. AI generates a contextual response.
4. AI responds to the customer.
5. AI escalates the conversation if necessary.

### Journey D: Human Handoff

1. AI identifies the need for human intervention.
2. Conversation enters the human support queue.
3. Human agent takes ownership.
4. Agent reviews the conversation history.
5. Agent continues the conversation.
6. Agent resolves the inquiry or returns the conversation to AI.

### Journey E: Product Data Synchronization

1. Business uploads or connects a product data source.
2. Sachi AI validates incoming data.
3. Product information is normalized.
4. Product catalog is updated.
5. Changes are synchronized when supported by the source.
6. Business can monitor synchronization status.

## 6. MVP Feature Prioritization

| Priority | Feature | Reason |
|---|---|---|
| P0 | Multi-tenant workspace | Foundation for SaaS operation |
| P0 | WhatsApp integration | Primary customer interaction channel |
| P0 | Product catalog | Foundation for product-related AI |
| P0 | AI Sales Assistant | Primary product value |
| P0 | AI Customer Support | Secondary product value |
| P0 | Knowledge Base | Business-specific information retrieval |
| P0 | Unified Inbox | Human intervention |
| P0 | Conversation Management | Supports customer interaction lifecycle |
| P1 | CSV/Excel import | Initial product data ingestion |
| P1 | Google Sheets integration | External product data source |
| P1 | Excel Online integration | External product data source |
| P1 | Standardized REST API integration | External system connectivity |
| P1 | Real-time synchronization mechanisms | Product data freshness |
| P1 | Basic synchronization monitoring | Integration reliability |

P0 represents essential product capabilities. P1 represents important supporting capabilities that should be prioritized according to implementation feasibility.

## 7. MVP Limitations

- Initial customer interaction is limited to WhatsApp.
- Product recommendations depend on available product catalog information.
- AI accuracy depends on the quality of business-provided knowledge.
- Real-time synchronization depends on external integration capabilities.
- CSV and Excel uploads represent imported data snapshots, not continuous synchronization.
- Custom POS and ERP integrations are not included.
- Advanced team management and analytics are not included.
- Human agents operate through the Sachi AI unified inbox.

## 8. MVP Success Metrics

The following are proposed initial targets. They must be validated through pilot usage and adjusted based on observed baselines.

| Metric | Initial Target |
|---|---|
| AI response success rate | At least 95% of valid inbound messages receive a successful response or controlled escalation |
| Product recommendation relevance | At least 85% positive relevance in reviewed recommendation samples |
| Grounded answer accuracy | At least 95% of sampled factual answers are supported by business data |
| Human handoff success | 100% of eligible handoff requests are successfully routed or clearly reported as failed |
| Product data synchronization | At least 99% successful processing of valid synchronization operations |
| Customer response latency | 95th percentile below 10 seconds for standard AI responses, excluding external service delays |
| Pilot business adoption | At least 3 businesses complete onboarding and actively use the MVP |

### Measurement Notes

- Response success must not be confused with answer correctness.
- Grounded answer accuracy should be evaluated using human-reviewed samples.
- Recommendation relevance should be assessed against customer requirements and preferences.
- Synchronization success should be measured only for valid operations and tracked separately from source availability.
- Business adoption should be measured through actual usage, not registrations alone.

## 9. MVP Acceptance Criteria

The MVP can be considered ready for pilot release when:

- Businesses can register and manage independent workspaces.
- Businesses can connect their WhatsApp accounts.
- Customers can interact with the AI agent through WhatsApp.
- AI can search and retrieve product information.
- AI can provide product recommendations and comparisons.
- AI can answer supported customer support inquiries.
- Businesses can provide product data through the implemented ingestion methods.
- Product updates can be processed and synchronization status can be monitored.
- Human agents can take over customer conversations through the unified inbox.
- Conversation history and ownership are maintained.
- Tenant data isolation is enforced.
- Core success metrics can be measured.

## 10. Future Product Roadmap

Potential capabilities for future releases include:

- Website live chat.
- Instagram and Facebook Messenger integrations.
- Additional POS and ERP integrations.
- Advanced analytics and reporting.
- Sales performance insights.
- Advanced AI agent customization.
- Automated customer engagement workflows.
- Advanced CRM capabilities.
- Multi-agent collaboration.
- More advanced business automation.

These features will be prioritized based on MVP results and customer feedback.