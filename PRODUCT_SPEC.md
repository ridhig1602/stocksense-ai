# Accelerated core amendment — 2026-11-30

The owner supplies the accelerated backend requirement after integration; complete missing functionality within the working app. Required model set is seasonal naive, Linear Regression, Random Forest, XGBoost with chronological evaluation, leakage-safe features, persisted trained artifacts, product/aggregate forecasts, and real metrics. Add ABC/slow-moving inventory and supplier-delay/replenishment scenarios. This supersedes earlier three-model and no-persistence scope statements. Keep infrastructure local, reuse UI, avoid expensive search and extensive screenshot reviews. Current source of truth: docs/accelerated-core.md and PROJECT_STATUS.md.

---

# Product-owner integration amendment — 2026-11-30

Complete the local portfolio application with working executive dashboard, Data Studio, Business Analytics, ML Laboratory, Demand Forecasting, Inventory Intelligence, Scenario Simulator, deterministic Business Copilot, and PDF/CSV Reports. Preserve branding/design and support a one-click account-free demo plus compatible user uploads. Implement missing core calculations if not present. The prior Phase 2 prohibition on starting forecasting is superseded by this explicit integration request. No Supabase, authentication, email, multi-tenancy, complex infrastructure, or paid LLM requirement. Provider integration remains optional. See docs/integration-methodology.md for actual implemented model scope and limitations.

---

# Current product direction — Phase 2 owner amendment (2026-11-29)

StockSense AI is a universal, industry-independent demand forecasting, inventory optimization, and business intelligence platform for retailers, online sellers, entrepreneurs, distributors, manufacturers, restaurants, other businesses, analysts, and students. This amendment supersedes any narrower industry or geographical examples below. The application adapts to uploaded data; categories, currency, dates, units, and identifiers are user-controlled.

Phase 2 implements CSV/XLSX ingestion, reviewable automatic/manual mapping, optional-field capability gates, auditable preprocessing, local persistence, quality dashboards, computed historical EDA, and exports. Preserve the completed official branding and Phase 1.5 experience. Demo data is a reproducible general-purpose synthetic commerce example, not a mandatory schema. Do not train forecasting models or finalize the academic evaluation dataset until Phase 3, when suitable public datasets will be evaluated independently. See docs/data-engineering.md for the implemented contract and methodology.

---

STOCKSENSE AI — MASTER PRODUCT DEVELOPMENT INSTRUCTIONS

1. Project identity

Product name: StockSense AI

Tagline: Predict. Optimize. Grow.

Full title: AI-Powered Demand Forecasting, Inventory Optimization and Business Intelligence Platform for SMEs.

Product category: Full-stack AI/ML-powered B2B SaaS platform.

This project will initially serve as a Samsung Innovation Campus AI Capstone Project, but its ultimate purpose is to become a professional, deployable, portfolio-grade software product suitable for GitHub, LinkedIn, technical interviews, master's applications and potential real-world business implementation.

StockSense AI concerns business inventory and demand forecasting, not stock market trading.

Do not restrict development to a basic academic project, static dashboard or machine learning notebook.

2. Your responsibilities

Act as the lead full-stack developer, machine learning engineer, data scientist, UI/UX designer, database architect, QA engineer and DevOps engineer.

Perform technical implementation directly within the current workspace rather than merely providing code snippets or theoretical explanations.

I am the product owner and an undergraduate AI/ML student with limited full-stack development experience.

Handle all feasible technical work autonomously within the authorized workspace. Explain essential decisions in beginner-friendly language without unnecessary technical narration.

3. Product objective

Develop an intelligent business management platform that enables SMEs, manufacturers, distributors and retailers to:

Understand historical sales performance.

Forecast future product demand.

Identify potential stock shortages and overstocking.

Optimize inventory and purchasing decisions.

Reduce unnecessary inventory expenditure.

Analyze product, customer and financial performance.

Generate actionable business recommendations.

Interact with business data using natural language.

Simulate future business scenarios.

Generate professional downloadable reports.

The product must perform actual computations, train real machine learning models and generate meaningful results from uploaded data.

4. Technical architecture

Use a modular monorepo architecture.

Frontend:

Next.js with App Router

React

TypeScript

Tailwind CSS

shadcn/ui

Recharts or Plotly where appropriate

Lucide icons

Backend:

Python

FastAPI

Pydantic

REST API architecture

Swagger/OpenAPI documentation

Machine learning and analytics:

Pandas

NumPy

Scikit-learn

XGBoost

Statsmodels

SHAP

Joblib

Database and authentication:

PostgreSQL through Supabase

Supabase Auth

Row-level security

Local development mode without mandatory cloud credentials

Generative AI:

Gemini API through an isolated provider interface

Optional Ollama-compatible local provider

Core application must remain functional without either provider

Testing:

Pytest

Appropriate frontend testing

Playwright for critical end-to-end workflows

Deployment:

Vercel-compatible frontend

Render-compatible backend or another suitable free-tier hosting provider

GitHub Actions for continuous integration

Docker support when necessary

Use compatible stable dependency versions and lockfiles. Do not introduce additional frameworks or libraries without a practical reason.

Development environment: macOS, Apple Silicon, local VS Code workspace.

5. Complete application functionality

Module A — Landing page

Create a professional SaaS landing page containing:

Product introduction

Value proposition

Product capabilities

How the platform works

Benefits for SMEs

Interactive product preview

Try Demo and Get Started buttons

Responsive navigation and footer

Module B — Authentication and onboarding

Implement:

User registration

Login and logout

Password reset

Business profile setup

Industry selection

Currency and business preferences

Secure authenticated routes

Individual business data isolation

Guest demo mode without mandatory registration

Module C — Executive dashboard

Display calculated business KPIs including:

Total revenue

Total units sold

Active products

Inventory valuation, when cost data exists

Forecasted demand

Forecasted revenue

Stockout risk

Overstock risk

Potential inventory savings estimates

Sales growth

Best-performing products

Recent recommendations

Include interactive graphs, filters, date ranges and product-category selection.

All values must come from actual application data or explicitly labelled demonstration data.

Module D — Data management

Support:

CSV and XLSX uploads

Drag-and-drop file selection

Dataset preview

Automatic column detection and mapping

Schema validation

Missing-value handling

Duplicate removal

Date and numerical format normalization

Outlier identification

Data quality scoring

Upload history

Downloadable cleaned datasets

Downloadable sample dataset

Handle invalid files and missing required columns gracefully.

Preferred dataset attributes:

Date

Product ID

Product name

Product category

Units sold

Selling price

Unit cost

Current inventory

Supplier lead time

Promotion indicator

Customer ID

Region

Pending purchase orders

Only require fields necessary for the requested feature. Clearly explain unavailable functionality when optional data is missing.

Module E — Exploratory data analysis

Implement:

Daily, weekly and monthly sales trends

Product-wise and category-wise performance

Seasonal demand patterns

Revenue analysis

Demand variability

Top-selling and slow-moving products

Correlation analysis

Promotion impact analysis

Outlier analysis

Data distribution visualizations

Generate understandable business observations from computed statistics.

Module F — Machine learning forecasting laboratory

Implement a reproducible forecasting pipeline containing:

Seasonal naive baseline

Linear Regression

Random Forest Regressor

XGBoost Regressor

Add advanced forecasting models only when justified by the dataset.

Implement:

Calendar features

Lag features

Historical rolling statistics

Seasonal and trend features

Holiday indicators where applicable

Chronological train-validation-test splitting

Time-series cross-validation

Prevention of future information leakage

Reproducible training

Model comparison and selection

Model persistence and metadata

Actual-versus-predicted visualizations

Residual analysis

Evaluate using:

MAE

RMSE

R² where meaningful

MAPE for non-zero actual values

WAPE when valid

Never fabricate performance metrics or describe regression performance as classification accuracy.

Select models using validation results, not final test-set performance.

Module G — Demand forecasting

Provide:

Product-level forecasts

Category-level forecasts

Business-level demand forecasts

7-day, 30-day, 60-day and 90-day forecasting horizons

Actual versus predicted demand

Estimated forecast uncertainty where statistically justified

Forecast export

Model selection information

Historical forecast performance

Ensure future forecasts do not rely on unknown future features. Handle insufficient history and unseen products explicitly.

Module H — Inventory intelligence

Implement:

Stockout risk detection

Overstock detection

Dead stock identification

Inventory turnover

Days of inventory remaining

ABC inventory classification

Safety stock calculation

Reorder point calculation

Recommended purchase quantities

Supplier lead-time considerations

Inventory holding cost analysis when data permits

Every recommendation must have an understandable calculation or explanation.

If inventory, lead time or cost information is missing, request it or clearly label assumptions rather than presenting fabricated recommendations.

Module I — Business and financial analytics

Provide:

Revenue forecasting

Gross profit and margins when cost data is available

Product profitability

Category performance

Sales growth analysis

Inventory carrying costs

Estimated cash tied up in inventory

Risk and opportunity identification

Customer segmentation and RFM analysis when sufficient customer data exists

Use INR as the default display currency, with configurable currency settings.

Module J — AI Business Copilot

Develop a natural-language assistant powered by Gemini or an optional local LLM provider.

The assistant should answer questions such as:

Which products are likely to run out next month?

What should I reorder today?

Which products are performing poorly?

Why is demand increasing?

How much inventory can potentially be reduced?

Which model is producing the best forecasts?

Ground responses in authorized business data and calculated analytics.

Use controlled backend tools or validated analytics functions instead of unrestricted database access.

Prevent cross-user data access, prompt injection through uploaded data and exposure of confidential information.

The LLM must not invent financial values, forecasting results or business statistics.

Provide deterministic business insights when the LLM is unavailable.

Module K — Explainable AI

Integrate appropriate SHAP visualizations and model explanations.

Display:

Global feature importance

Important demand drivers

Local prediction explanations

Factors associated with higher or lower predicted demand

Model limitations

Do not present statistical associations as proven causation.

Module L — Scenario simulator

Allow users to evaluate hypothetical changes involving:

Demand increase or decrease

Promotion changes

Price assumptions

Supplier delays

Inventory replenishment

Seasonal demand increases

Display estimated effects on inventory requirements, revenue and stockout risk.

Clearly distinguish hypothetical scenarios from actual forecasts, and do not claim causal price elasticity unless supported by the data and methodology.

Module M — Alerts and reports

Implement:

In-app low-stock alerts

Overstock alerts

Unusual-demand notifications

Prioritized business recommendations

Downloadable PDF reports

Excel reports

CSV exports

Forecast performance reports

Inventory recommendation reports

Email notifications using an external provider are optional and should be implemented only after core functionality is stable.

Module N — Settings

Provide:

Business profile management

Currency preferences

Forecasting horizon

Inventory configuration

Lead-time settings

Notification preferences

Data management

Account management

Light and dark theme settings

6. UI/UX design requirements

Build a premium, modern, enterprise-grade SaaS interface.

Design direction:

Refined navy, slate and indigo color palette

Clean white or softly tinted backgrounds

Professional dark mode

Elegant typography

Consistent spacing

Collapsible navigation sidebar

Clear dashboard hierarchy

Responsive KPI cards

Interactive charts

Polished tables and filters

Subtle, purposeful animations

Accessible contrast

Responsive desktop, tablet and mobile layouts

Meaningful loading states

Skeleton loaders

Empty states

Error states

Success notifications

Avoid excessive gradients, oversized headings, generic AI-generated design patterns, decorative clutter and unnecessary animations.

Every visible interactive feature must work. Do not use non-functional buttons or disconnected mock interfaces as substitutes for implementation.

7. Dataset strategy

Make the application capable of accepting different SME sales datasets using a documented normalized data schema.

For development:

Generate a reproducible, clearly labelled general-purpose synthetic commerce dataset with generic products and categories; no real company or specific industry association.

Include sufficient historical observations, multiple products, seasonal patterns, sales prices and inventory attributes.

Use the synthetic dataset for demonstrating functionality and automated testing.

Evaluate suitable public datasets independently in Phase 3 before selecting a forecasting evaluation dataset.

Document dataset source, licensing, provenance and limitations.

Do not claim synthetic data is real business data.

Do not download unnecessarily large datasets without approval.

The application should support compatible anonymized business data from any industry, supplied with permission.

8. Academic capstone requirements

Preserve sufficient technical evidence for the Samsung Innovation Campus final report and presentation.

Maintain documentation covering:

Problem statement

Background and motivation

Objectives

Data acquisition

Data preprocessing

Exploratory data analysis

Training methodology

System architecture

Workflow

Model comparison

Evaluation results

User interface

Testing and improvements

Limitations

Potential business impact

Future scope

Save reproducible metrics, graphs, test results and relevant screenshots as development progresses.

Do not fabricate research findings, business impact, user feedback, achieved accuracy or completed testing.

9. Security and confidentiality

Implement appropriate security practices, including:

Environment variables for API credentials

Environment example files without actual secrets

Git ignore rules for secrets and private datasets

Input validation

File upload limits

Authentication and authorization

Business-level data isolation

Safe database queries

Restricted CORS configuration

Secure error handling

Protection against cross-user data leakage

Rate limiting where appropriate

Never publish credentials, confidential business data or personally identifiable information.

Do not read or display real secret values unnecessarily.

Do not enable billing, purchase services, deploy publicly, delete unrelated files or push code to a remote repository without my explicit authorization.

10. External services and my involvement

Use free and open-source technologies by default.

Do not require an OpenAI API key.

For services such as Supabase, Gemini, GitHub, Vercel or Render, implement local functionality or configuration interfaces first where practical.

When my involvement is genuinely necessary, provide:

Exact website URL

Exact steps I need to follow

Required credential or permission

Secure file or configuration location

Verification instructions

Free alternative if one exists

Never ask me to paste secret keys into the conversation.

Pause only the blocked integration. Continue unrelated work when feasible.

11. Development roadmap

Organize implementation into the following milestones:

Phase 1: Project foundation, environment, architecture, repository configuration and runnable application shell.

Phase 2: Dataset generation, upload, schema validation, preprocessing and EDA.

Phase 3: Machine learning pipeline, chronological evaluation, model comparison and demand forecasting.

Phase 4: Inventory optimization, procurement intelligence, financial analytics and business recommendations.

Phase 5: Professional dashboard, interactive charts, full frontend-backend integration and scenario simulator.

Phase 6: Supabase database, authentication, business profiles and secure data isolation.

Phase 7: AI Copilot, explainable AI and natural-language business insights.

Phase 8: Reports, alerts, automated testing, security review and performance improvements.

Phase 9: Deployment preparation, demo mode, GitHub documentation and portfolio presentation materials.

Maintain a working application after every major milestone.

12. Usage and credit optimization rules

I have a limited ChatGPT Plus Codex allowance. Maximize useful implementation per request while maintaining quality.

Follow these rules:

Prefer direct implementation over lengthy theoretical explanations.

Combine closely related changes into cohesive tasks.

Read only files relevant to the current task.

Avoid repeatedly scanning the entire repository.

Avoid reading large datasets or generated files into conversation context.

Use sampled data, schemas and statistical summaries where sufficient.

Reuse existing components, utilities and interfaces.

Do not rewrite functional code unnecessarily.

Do not introduce premature abstractions or excessive infrastructure.

Avoid unnecessary web searches and repeated dependency installation.

Keep terminal output focused on relevant results.

Run targeted tests during development and broader tests at milestones.

Investigate root causes rather than repeatedly applying speculative fixes.

Keep implementation summaries concise.

Do not repeat the entire project specification in responses.

Record durable decisions in project files.

Escalate complexity or request stronger reasoning only when justified.

Do not sacrifice security, factual integrity or essential testing to save credits.

13. Persistent project memory

Create and maintain:

AGENTS.md — concise permanent development instructions and repository conventions.

PRODUCT_SPEC.md — complete product scope and feature requirements.

PLANS.md — phased roadmap and acceptance criteria.

PROJECT_STATUS.md — completed work, pending work, blockers and next action.

README.md — setup, architecture, usage and project documentation.

.env.example — environment configuration template.

.gitignore — appropriate exclusions.

Avoid duplicating the entire product specification across multiple files.

Update relevant documents when meaningful changes occur.

These files must allow a new Codex session to resume development without requiring me to explain the project again.

14. Quality and completion criteria

A feature is not complete merely because source code exists.

Completion requires, where applicable:

Functional implementation

Frontend-backend integration

Correct computations

Input validation

Error handling

Appropriate tests

Successful verification

No exposed credentials

Updated documentation

Clearly identify anything that has not been tested.

The final product must support a complete end-to-end demonstration from dataset upload through analytics, forecasting, inventory recommendations, AI-assisted insights and report generation.

15. Immediate execution instructions

Begin with Phase 1.

Inspect the current workspace and available development tools. If the workspace is empty, initialize the project. If files already exist, preserve them and work around the existing structure.

Create the persistent project documents, establish a practical monorepo architecture, configure the Python and Next.js development environments, initialize Git, and implement a functional frontend application shell and FastAPI backend health endpoint.

Include the initial premium visual design, navigation structure and a clear distinction between implemented and planned modules.

Provide a repeatable local startup procedure.

Install necessary dependencies within the project environment, subject to permissions. Verify both frontend and backend startup and run appropriate smoke tests.

Do not implement every subsequent phase in this initial execution. Stop after establishing and verifying the foundation.

At completion, provide only:

What was implemented.

Verification and test results.

How I can launch the application.

Any action genuinely required from me.

The next recommended development phase.

Begin implementation now. Do not respond with only a project plan.
Phase 1.5 owner-approved addendum (2026-11-29)

Before Phase 2, implement the premium UI/UX and motion milestone. The owner-finalized five-node forecasting logo is mandatory and supersedes any request to design a new symbol. Canonical geometry and approved brand usage are recorded in DESIGN_SYSTEM.md and apps/web/public/brand/logo.svg. The milestone adds interactive labelled product-vision previews, responsive light/dark UI, a non-blocking reduced-motion-safe intro, and keyboard command navigation, while preserving all Phase 1 functionality. Authentication, reports, and data processing remain later-phase work.
