# AGENTIC ALERT RESOLUTION SYSTEM (AARS)

A multi-agent system for automated banking transaction monitoring alert investigation and resolution using LLM-based decision making.

---

## Prerequisites

- Python 3.10 or higher
- UV package manager
- Groq API key

---

## Installation

### Step 1: Install UV (if not already installed)

**For macOS and Linux:**
```bash
curl -LsSf https://astral.sh/uv/install.sh | sh
```

**For Windows:**
```powershell
powershell -c "irm https://astral.sh/uv/install.ps1 | iex"
```

**Verify installation:**
```bash
uv --version
```

### Step 2: Get Groq API Key

1. Go to [https://console.groq.com/](https://console.groq.com/)
2. Sign up or log in to your account
3. Navigate to **API Keys** section
4. Click **"Create API Key"**
5. Copy the generated API key (it will only be shown once)

### Step 3: Set Up Environment

1. Clone or download this project
2. Navigate to project directory:
```bash
   cd path/to/agentic-alert-resolution-system
```

3. Create a `.env` file in the project root:
```bash
   touch .env
```

4. Open `.env` file and add your Groq API key:
```
   GROQ_API_KEY=your_api_key_here
```
   Replace `your_api_key_here` with your actual Groq API key

### Step 4: Install Dependencies

Run the following command to install all required packages:
```bash
uv sync
```

This will automatically create a virtual environment and install all dependencies listed in `pyproject.toml`

---

## Running the Application

To start the system:
```bash
uv run main.py
```

The application will display a menu with 5 pre-configured banking alerts:

- **0.** A-001 - Velocity Spike (Layering)
- **1.** A-002 - Below-Threshold Structuring
- **2.** A-003 - KYC Inconsistency (Business vs Transaction)
- **3.** A-004 - Sanctions List Hit (Minor Match)
- **4.** A-005 - Dormant Account Activation

Select an alert by entering its number (0-4) and press Enter.  
Type `q` and press Enter to quit the application.

---

## Project Structure
```
project/
├── agents/
│   ├── __init__.py
│   ├── orchestrator_agent.py      # Hub - Routes alerts to spokes
│   ├── investigator_agent.py      # Spoke - Transaction history
│   ├── context_gatherer_agent.py  # Spoke - KYC profiles
│   ├── adjudicator_agent.py       # Spoke - Decision making
│   └── aem_agent.py                # Spoke - Action execution
│
├── custom_dataclasses/
│   ├── __init__.py
│   └── CustomDataclass.py          # Data models
│
├── data/
│   ├── alerts.json                 # Pre-configured alerts
│   ├── transactions.json           # Mock transaction data
│   ├── kyc_details.json            # Mock KYC profiles
│   └── SOP.json                    # Standard Operating Procedures
│
├── llm/
│   ├── __init__.py
│   └── get_model.py                # Groq LLM client setup
│
├── tools/
│   ├── __init__.py
│   ├── data_access.py              # Database query tools
│   └── sop_tool.py                 # SOP retrieval tool
│
├── main.py                         # Application entry point
├── .env                            # Environment variables (create this)
└── README.md                       # This file
```

---

## How It Works

The system follows a **Hub-and-Spokes architecture**:

### 1. ORCHESTRATOR (Hub)
- Receives alerts
- Routes to appropriate spoke agents
- Coordinates workflow

### 2. INVESTIGATOR (Spoke)
- Retrieves historical transaction data
- Analyzes transaction patterns

### 3. CONTEXT GATHERER (Spoke)
- Retrieves customer KYC profiles
- Provides customer context

### 4. ADJUDICATOR (Spoke)
- Analyzes all findings using LLM
- Makes resolution decisions based on SOP rules
- Determines required actions

### 5. ACTION EXECUTION MODULE (Spoke)
- Executes final actions:
  - SAR Preparation
  - Transaction Blocking
  - Alert Closure
  - Request for Information (RFI)
  - IVR Call Initiation

---

## Alert Scenarios

### A-001: Velocity Spike (Layering)
Detects unusual transaction velocity coupled with large inbound credit

### A-002: Below-Threshold Structuring
Detects multiple cash deposits just below reporting threshold

### A-003: KYC Inconsistency
Detects transactions inconsistent with customer profile

### A-004: Sanctions List Hit
Detects potential sanctions list matches requiring verification

### A-005: Dormant Account Activation
Detects suspicious reactivation of dormant accounts

---

## Troubleshooting

### Problem: "GROQ_API_KEY environment variable not set"
**Solution:** Ensure `.env` file exists in project root with valid API key

### Problem: "No module named 'autogen_core'"
**Solution:** Run `uv sync` to install dependencies

### Problem: "Permission denied" when running uv commands
**Solution:** On Unix systems, ensure UV is in your PATH or use full path

### Problem: LLM returns errors
**Solution:** Check your Groq API key is valid and has available credits

### Problem: Invalid alert selection
**Solution:** Enter a number between 0-4, or `q` to quit

---

## Dependencies

- **autogen-core**: Multi-agent framework
- **autogen-ext**: Extended autogen functionality
- **python-dotenv**: Environment variable management
- **groq**: LLM API client

All dependencies are automatically installed with `uv sync`

---

## Notes

- The system uses simulated data for demonstration purposes
- All database operations are mocked using JSON files
- LLM decisions are based on the Groq API (llama-3.3-70b-versatile model)
- Actions are simulated with console output (no real transactions affected)

---

## Support

For issues with:
- **UV installation**: [https://docs.astral.sh/uv/](https://docs.astral.sh/uv/)
- **Groq API**: [https://console.groq.com/docs](https://console.groq.com/docs)
- **Project issues**: Contact the development team

---