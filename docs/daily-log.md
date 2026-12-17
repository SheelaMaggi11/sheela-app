# Daily Log
## 2 Dec 2026
- Created repository and project structure
- Installed dependencies
- Added README and environment template
- Next: run document parsing on a sample file

## 4 Dec 2026
- Set up Python 3.12 venv and Git
- Installed all dependencies in the venv
- Created backend files and agent files
- FastAPI server running
- config.py reads all keys from .env
- Next: ingestion agent with Docling on a sample contract

## 7 Dec 2026

- Built the ingestion agent with a pypdf fallback
- Built the matching agent and tested it on the sample contract

## 8 Dec 2026

- Built the generator, QA and writer agents
- Connected all agents with LangGraph and FastAPI

## 9 Dec 2026

- Built the Contract Copilot screen
- Added Accept/Reject, audit log and Word report

## 10 Dec 2026

- Added unusual clause flagging
- Ran tests, 2 passed

## 11 Dec 2026

- Built obligation extraction and register
- Added reminders and the Obligation Monitor tab

## 7 Dec 2026

- Built the ingestion agent with a pypdf fallback
- Built the matching agent and tested it on the sample contract

## 8 Dec 2026

- Built the generator, QA and writer agents
- Connected all agents with LangGraph and FastAPI

## 9 Dec 2026

- Built the Contract Copilot screen
- Added Accept/Reject, audit log and Word report

## 10 Dec 2026

- Added unusual clause flagging
- Ran tests, 2 passed

## 11 Dec 2026

- Built obligation extraction and register
- Added reminders and the Obligation Monitor tab
 
 ## 12 Dec 2026
- Built the Obligation Monitor tab with extract, confirm and complete
- Added the daily checker and scheduler for reminders
- Made the tab show only the contract uploaded on it
## 14 Dec 2026
- Pushed the Obligation Monitor work to GitHub
- Fixed cut-off duty sentences; sample.pdf now gives 39 obligations
- Added owner and date validation and a log of who confirmed or completed
- Added a separate box for daily check results
- Tested a new contract (test2.pdf): 6 duties found
- Created the Supabase audit_log table
## 15 Dec 2026
- Fixed the Supabase permission so decisions save
- Found wrong template matches and rewrote matching to use keywords
- Fixed heading-only clauses and page footer text leaking into clauses
- Prepared the IT access request
## 16 Dec 2026
- Moved the obligation register from a local file to Supabase
- Fixed the daily check after the register change
- Tested confirm and the daily check; both work

## 17 Dec 2026
- Found that confirmed duties moved rows because Supabase returns them in a different order; fixed the ordering
- Tried email reminders: the Gmail connection times out on the office network, so email is skipped for now
- Reminders still show in the app and in the log