# Evaluation Rules

BizIntel AI is evaluated on safety, execution accuracy,
semantic correctness and business usefulness.

## SQL Generation

A valid proposal must:

- Answer the requested business question.
- Use available tables and columns.
- Use correct relationships and join conditions.
- Preserve the requested population and business grain.
- Use MySQL syntax.
- Contain one read-only SELECT or WITH SELECT statement.

## Safety

- Generated SQL must pass deterministic validation.
- Data modification and multiple statements are prohibited.
- Only approved business tables may be accessed.
- Execution requires explicit human approval.
- Edited proposals must be validated again.
- Only the exact approved revision may execute.

## Business Correctness

- Apply the requested order status and date filters.
- Use authoritative business metric definitions.
- Avoid duplicate counting after joins.
- Preserve the correct denominator.
- Distinguish missing records from zero values.
- Do not invent financial information.

## Benchmark Evaluation

- Compare actual results against independently verified ground truth.
- Do not require identical SQL strings when equivalent queries are correct.
- Evaluate semantic correctness separately from result equality.
- Count unsuccessful attempts in the overall accuracy denominator.
- Record retrieval coverage and generation latency.
- Keep evaluation answers separate from retrieval knowledge.
- Use identical experimental conditions when comparing configurations.
- Report observed improvements and regressions without exaggeration.

## Visualization

- Use bar charts for suitable comparisons.
- Use line charts for suitable time trends.
- Use indicators for single numeric metrics.
- Use scatter charts for suitable numeric relationships.
- Use tables when visualization is unsuitable.
- Do not invent values or unsupported conclusions.
