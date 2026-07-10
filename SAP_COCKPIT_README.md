# SAP Cockpit — Neuro SAN multi-agent solution

This is a ready-to-run [Neuro SAN Studio](https://github.com/cognizant-ai-lab/neuro-san-studio) project
implementing **SAP Cockpit**: a multi-agent AI assistant that sits on top of an SAP system and turns a
single plain-English message into a fully investigated, cross-checked, expert-level answer.

Everything needed is already wired into this copy of `neuro-san-studio` — no files are missing. Open the
folder in VS Code, follow the 4 steps below, and it runs.

## What was added for this hackathon

| File | Purpose |
|---|---|
| `registries/industry/sap_cockpit.hocon` | The agent network definition (the "org chart" of AI agents) |
| `registries/industry/manifest.hocon` | One line added (`"industry/sap_cockpit.hocon": true`) so the network gets served |
| `coded_tools/industry/sap_cockpit/sap_mock_data.py` | Mock SAP data: vendors, invoices (MIR4), IDocs (WE02), pricing conditions (VK11/12), change requests, SAP Notes |
| `coded_tools/industry/sap_cockpit/invoice_diagnostics_tool.py` | Python `CodedTool`: investigates blocked/failing vendor invoices |
| `coded_tools/industry/sap_cockpit/idoc_monitor_tool.py` | Python `CodedTool`: scans and decodes overnight IDoc interface errors |
| `coded_tools/industry/sap_cockpit/pricing_impact_tool.py` | Python `CodedTool`: analyzes downstream impact of a proposed pricing condition change |
| `coded_tools/industry/sap_cockpit/change_request_validator_tool.py` | Python `CodedTool`: checks a change/transport request's readiness for production |
| `coded_tools/industry/sap_cockpit/sap_notes_tool.py` | Python `CodedTool`: looks up the SAP Note tied to an error code |
| `coded_tools/industry/sap_cockpit/incident_report_tool.py` | Python `CodedTool`: formats a Markdown incident report from findings other agents gathered |

## The agent team

```
                     ┌────────────────┐
                     │  sap_cockpit   │   ← front man, talks to the user
                     └───────┬────────┘
        ┌───────────┬────────┼─────────────┬────────────────┐
        ▼           ▼        ▼             ▼                ▼
 invoice_       idoc_    pricing_impact_  change_request_  incident_
 specialist   specialist    analyst         validator      report_writer
     │             │            │               │               │
     ▼             ▼            ▼               ▼               ▼
Invoice-       IDoc-        Pricing-        ChangeRequest-   IncidentReport-
DiagnosticsAPI MonitorAPI   ImpactAPI       ValidatorAPI     GeneratorAPI
     │             │
     ▼             ▼
 SapNotesAPI   SapNotesAPI   (shared SAP Notes lookup tool)
```

* **invoice_specialist** — mimics an FI consultant working transaction `MIR4`.
* **idoc_specialist** — mimics a Basis/integration engineer working `WE02`/`WE05`.
* **pricing_impact_analyst** — mimics a pricing analyst checking `VK11`/`VK12`/`VK13` before committing a change.
* **change_request_validator** — mimics a release manager reviewing `SE01`/`SE09`/ChaRM before approving a transport.
* **incident_report_writer** — compiles whatever the other agents found into one Markdown incident report.

Every specialist calls into real Python (`CodedTool`) functions that query a small, internally-consistent
mock SAP dataset (`sap_mock_data.py`) instead of guessing from the LLM's training data. Swap the lookups in
each tool for real RFC/BAPI/OData calls to point this at a live SAP system later — the agent network and
prompts don't need to change.

## Run it

This branch is pre-configured to use Mistral by default (see `hackathon.md`), but any provider in
`config/developer_llm_config.hocon` works if you set the matching key instead.

1. Create a `.env` file in the project root:

   ```
   MISTRAL_API_KEY=<your_api_key>
   ```

   (Get a key from <https://admin.mistral.ai>. To use OpenAI/Anthropic/etc. instead, see `.env.example`
   and `config/developer_llm_config.hocon`.)

2. Create and activate a virtual environment, then install dependencies, from the project root:

   ```bash
   python -m venv venv
   source venv/bin/activate   # Windows: .\venv\Scripts\activate.bat
   export PYTHONPATH=`pwd`    # Windows: set PYTHONPATH=%CD%
   pip install -r requirements.txt
   ```

3. Start the server + UI with one command:

   ```bash
   python -m neuro_san_studio run
   ```

4. Open <http://localhost:4173/> and pick **sap_cockpit** from the agent list.

## Try these prompts

* "Apex Steel's invoices are failing to post. Find out why and give me a fix."
* "Check overnight IDoc errors and tell me what's broken and how to resolve it."
* "I want to raise the base price PR00 on material 100-2045 to 48.50. What would that impact?"
* "Is change request DEVK900123 safe to transport to production?"
* "Apex Steel's invoices are failing, IDoc errors are piling up, and I need an incident report for my
  manager, all by end of day."

That last prompt is the one from the pitch — it triggers `sap_cockpit` to fan the work out to
`invoice_specialist` and `idoc_specialist` in parallel, then hand everything to
`incident_report_writer` for one final compiled report.

## Extending this for a real SAP backend

Each `CodedTool`'s `invoke()` method is the only place that touches "SAP data." To connect to a real
system, replace the lookups against `sap_mock_data.py` with:

* `pyrfc`/JCo calls to BAPIs (e.g. `BAPI_INCOMINGINVOICE_GETDETAIL`, `IDOC_READ_COMPLETELY`)
* An OData/API Hub Gateway service consumed over HTTPS
* A message queue or CDS view already streaming IDoc/application-log status changes

The agent instructions and HOCON graph do not need to change — they only depend on the tool's
input/output shape, not on where the data comes from.
