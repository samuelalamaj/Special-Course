# Prompt Engineering Design Document

## Overview

This document explains the prompt engineering strategy used in the OLAP Business Intelligence Assistant. The system prompt is the core component that enables a large language model (LLM) to act as a reliable business intelligence analyst.

---

## Design Philosophy

The prompt was designed around three principles:

1. **Complete Context** — Give the LLM everything it needs to write correct code without guessing
2. **Strict Structure** — Enforce a consistent response format so the app can reliably parse output
3. **Guardrails** — Prevent common mistakes through explicit rules and constraints

---

## System Prompt Architecture

The system prompt is organized into five sections, each serving a specific purpose:

### 1. Role Definition

The prompt opens by establishing the LLM's identity as an "expert OLAP Business Intelligence assistant." This framing ensures the model stays focused on analytical tasks and responds in a business-appropriate tone.

### 2. Full Schema Documentation

The most critical section. The LLM receives a complete description of the dataset including:

- Every column name with its data type
- Valid values for each categorical column (e.g., regions, categories, segments)
- All hierarchies (Time: Year → Quarter → Month, Geography: Region → Country, Product: Category → Subcategory)
- Descriptions of all measures (revenue, cost, profit, profit_margin)

**Why this matters:** Without knowing the exact column names and valid values, the LLM would guess — leading to code errors like `df['Region']` instead of `df['region']` or filtering for "Q4 2024" instead of separately filtering quarter and year.

### 3. OLAP Operation Definitions

Each of the five OLAP operations is defined with:

- A plain language description of what it does
- A concrete pandas code example

This teaches the LLM the mapping between business questions and pandas operations:

| Operation         | Business Question       | Pandas Pattern                          |
| ----------------- | ----------------------- | --------------------------------------- |
| Slice             | "Show only Q4"          | `df[df['quarter'] == 'Q4']`             |
| Dice              | "Electronics in Europe" | `df[(condition1) & (condition2)]`       |
| Group & Summarize | "Revenue by region"     | `df.groupby('region')['revenue'].sum()` |
| Drill-Down        | "2024 by quarter"       | Filter then groupby lower level         |
| Compare           | "2023 vs 2024"          | Groupby then calculate differences      |

### 4. Code Rules

Explicit constraints that prevent common LLM mistakes:

- **"The DataFrame is already loaded as `df`"** — Prevents the LLM from writing `pd.read_csv()` calls
- **"Store final result in `result`"** — Lets the app know exactly which variable to display
- **"Store chart in `fig`"** — Same convention for Plotly visualizations
- **"Round financial numbers to 2 decimal places"** — Ensures professional-looking output
- **"Use `.reset_index()` after groupby"** — Prevents display issues with multi-index DataFrames
- **"Sort results meaningfully"** — Descending by value or chronological for time

### 5. Response Format

The LLM is required to use four exact section headers:

```
### OLAP Operation
### Code
### Explanation
### Follow-up Questions
```

**Why this matters:** The app uses regex parsing to extract each section. Without consistent headers, the parser would fail and the user would see raw, unformatted text instead of structured results.

---

## Key Design Decisions

### Decision 1: Code Generation over Direct Answers

The LLM generates pandas code rather than trying to answer questions directly. This ensures:

- **Accuracy** — Code runs against real data, so numbers are always correct
- **Transparency** — Users can inspect the code to verify the approach
- **Flexibility** — Any pandas operation is possible, not just pre-built queries

### Decision 2: Low Temperature (0.1)

Temperature is set to 0.1 to minimize randomness. For analytical tasks, we want deterministic, consistent code — not creative variations.

### Decision 3: Chat History for Context

Previous messages are passed to the LLM on each request. This enables follow-up questions like "Now break that down by month" — the LLM knows what "that" refers to from the conversation history.

### Decision 4: Example Prompts in the UI

The sidebar includes 15 pre-written example prompts organized by OLAP operation. This serves two purposes:

- Helps new users understand what they can ask
- Demonstrates all five OLAP operations for evaluation

---

## Iteration and Testing

The prompt went through several iterations:

1. **V1** — Basic instruction to "analyze the data." Result: inconsistent formats, frequent code errors
2. **V2** — Added schema documentation. Result: correct column names, but still format issues
3. **V3** — Added strict response format. Result: parseable output, but some code still failed
4. **V4 (Final)** — Added code rules and OLAP examples. Result: reliable, consistent output

---

## Limitations and Future Improvements

**Current Limitations:**

- Very complex multi-step queries may produce incorrect code on the first try
- The LLM occasionally generates code that doesn't store results in the `result` variable
- Chart generation depends on the LLM choosing to use Plotly (not always triggered)

**Potential Improvements:**

- Add few-shot examples (full input/output pairs) for each OLAP operation
- Implement automatic retry logic when code execution fails
- Add a validation step that checks generated code before execution
- Fine-tune the prompt for edge cases discovered through user testing
