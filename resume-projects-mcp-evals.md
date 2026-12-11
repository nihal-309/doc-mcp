# Resume-Worthy Projects: MCP + Evals

Each idea pairs a practical MCP integration with an evaluation harness, which is the combination hiring managers look for in AI engineering roles.

## 1. Multi-Source Research Assistant with Citation Evals

Build an MCP client that connects to several servers (web search, a local document store, and a notes or Notion server) and answers questions with citations. The eval suite uses a fixed set of questions with known source documents and scores answers on groundedness (every claim traces to a source), citation accuracy, and refusal when the sources do not contain the answer. Track these metrics across prompt and model changes to show regression testing.

Why it stands out: it shows you can orchestrate multiple tools and measure factual reliability, not just demo it.

## 2. Developer Ops Agent with Tool-Call Evals

Create an MCP server that exposes GitHub or GitLab actions such as listing issues, reading CI logs, and opening draft PRs. Pair it with an agent that triages failing builds. The evals replay recorded CI failures and check whether the agent picks the right tool, passes correct arguments, and avoids destructive actions. Measure tool-selection accuracy and unsafe-action rate.

Why it stands out: tool-use correctness and safety testing are a common gap in portfolios.

## 3. Personal Finance Q&A over MCP with Guardrail Evals

Expose a CSV or bank-export parser as an MCP server with read-only tools for spending summaries, category totals, and anomaly detection. The agent answers budget questions. Evals include numeric accuracy checks (the model's totals must match a deterministic calculation), prompt-injection tests hidden in transaction memos, and tests that confirm the agent never invents transactions.

Why it stands out: it demonstrates numeric verification and adversarial testing on structured data.

## 4. Customer Support Triage Bot with LLM-as-Judge Evals

Build a support-ticket classifier and reply drafter that calls an MCP server for order lookup and knowledge-base search. Create a labeled dataset of about 100 tickets and use an LLM judge, calibrated against a small human-labeled subset, to score reply helpfulness, tone, and policy compliance. Report judge-human agreement so the evaluation method itself is credible.

Why it stands out: calibrating an LLM judge against human labels is a sought-after skill.

## 5. Local MCP Server for Your Own Workflow, with Regression Tests

Build a small MCP server that automates something you do repeatedly, such as summarizing your calendar, managing a study tracker, or pulling job listings into a sheet. Write tests that run the server against a mock backend and an eval that checks the agent's answers over a fixed set of prompts. Publish the server on GitHub with a clear README.

Why it stands out: it is a real, usable product and it shows end-to-end ownership.

## Suggested Reading

- Model Context Protocol documentation and specification, at modelcontextprotocol.io
- Anthropic's documentation on tool use and building effective agents, at docs.claude.com
- Hamel Husain's writing on evals for AI products, which covers error analysis and building eval datasets
- The LangSmith and Braintrust docs on evaluation datasets and scoring, useful for structuring your harness

## Picking One

Choose the project that matches the roles you are targeting. For product-engineering roles, option 1 or 5 works well. For agent or platform roles, option 2 is strongest. Keep the scope small enough to finish in two to three weeks, and make the eval results visible in the README with a table of metrics across versions.
