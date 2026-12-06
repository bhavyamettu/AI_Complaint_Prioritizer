# 🤖 AI Complaint Prioritizer — Community Complaint Platform

> **"Report. Prioritize. Resolve."**  
> An intelligent civic grievance system that acts as a bridge between citizens and municipal engineering departments. It simplifies complaint reporting via voice/text, automatically identifies category, department, and priority using AI, and continuously follows up until verified resolution.

---

## 🌟 Key Features

1. **Dual-Mode Accessible Reporting**:
   - **Type Mode**: Standard text description, address, ward, and photo/video evidence upload.
   - **🎤 Voice Mode**: Integrated Web Speech API (`SpeechRecognition`) for real-time speech-to-text with audio waveform animations. "Tap and speak your problem".
2. **Intelligent AI Engine**:
   - **Category Identification**: NLP tokenization and semantic analysis across 14 civic categories.
   - **Automated Department Routing**: Direct automated dispatch to 11 municipal departments (Sanitation, Roads & Engineering, Drainage, Water Supply, Electrical, Sewerage, Traffic, Animal Control, Parks, Environmental, Public Safety).
   - **Multi-Factor Priority Scoring**: Assigns **Critical 🔴 (24h SLA)**, **High 🟠 (48h SLA)**, **Medium 🟡 (72h SLA)**, or **Low 🟢 (120h SLA)** based on hazard severity, vulnerable location proximity (schools/hospitals), stagnation duration, and duplicate density.
   - **Explainable AI Reasoning**: Generates transparent rationale for every routing and priority decision.
3. **Continuous Follow-Up & Multi-Tier Escalation Engine 🔔**:
   - **Day 1**: Dispatched to department with SLA countdown.
   - **Day 2**: Automated Reminder #1 to field squad.
   - **Day 3**: Automated Reminder #2 (Urgent) to Department Head.
   - **Day 5**: Escalation Level 1 to Senior Zonal Officer.
   - **Day 7**: Escalation Level 2 to Municipal Commissioner Taskforce.
   - **Live Time-Lapse Simulation**: Includes an interactive **"Fast-Forward Time (+1 Day)"** button in the officer portal to demonstrate live reminders and escalation triggers.
4. **Citizen 6-Stage Tracking Portal**:
   - Unique Complaint ID format: `AICP-2026-00101`.
   - Real-time visual progress stepper: `Submitted` → `AI Analyzed` → `Department Assigned` → `Accepted` → `In Progress` → `Resolved` → `Citizen Confirmed`.
   - Resolution proof viewer and 5-star citizen satisfaction feedback.
5. **Municipal Officer Portal & Kanban Dashboard**:
   - Priority metric cards (🔴 🟠 🟡 🟢 ⚠️ ✅).
   - Table view and interactive Kanban drag-style board.
   - Field worker assignment, remarks logging, and resolution photo proof upload.
6. **Public Community Analytics**:
   - Real-time citywide statistics, category distribution charts (Chart.js), department resolution leaderboard, and interactive Leaflet map.

---

## 🚀 How to Run Locally

### Option 1: 1-Click Launch (Windows)
Double-click `run.bat` or execute in PowerShell:
```powershell
.\run.ps1
```

### Option 2: Command Line
```bash
# 1. Install dependencies
pip install -r requirements.txt

# 2. Run the application
python app.py
```

Open your browser and navigate to:
- **Citizen Portal**: [http://127.0.0.1:5000/](http://127.0.0.1:5000/)
- **Report Complaint**: [http://127.0.0.1:5000/report](http://127.0.0.1:5000/report)
- **Track Complaint**: [http://127.0.0.1:5000/track](http://127.0.0.1:5000/track)
- **Department Portal**: [http://127.0.0.1:5000/department/dashboard](http://127.0.0.1:5000/department/dashboard)
- **Community Analytics**: [http://127.0.0.1:5000/community](http://127.0.0.1:5000/community)

---

## 📁 Project Structure

```
AI Complaint Prioritizer/
├── app.py                      # Flask entry point & custom template filters
├── config.py                   # App configurations, SLA policies, department definitions
├── requirements.txt            # Python dependencies
├── run.bat                     # Windows batch launcher
├── run.ps1                     # PowerShell launcher
├── README.md                   # Project documentation
│
├── database/
│   ├── db.py                   # SQLite connection & query helpers
│   ├── schema.sql              # Relational SQL schema with foreign keys & indexes
│   └── seed_data.py            # Automated seeder with realistic departments & sample complaints
│
├── services/
│   ├── ai_engine.py            # NLP classification, department routing & priority scoring
│   ├── escalation_service.py   # SLA monitoring, automated reminders & multi-tier escalations
│   └── analytics_service.py    # Community metrics & department leaderboard aggregation
│
├── routes/
│   ├── citizen_routes.py       # Home, report complaint, track status, citizen confirmation
│   ├── department_routes.py    # Department login, dashboard (table/kanban), proof upload, simulation
│   ├── community_routes.py     # Public community dashboard, department directory, about page
│   └── api_routes.py           # REST APIs (live AI preview, search, metrics)
│
├── static/
│   ├── css/
│   │   ├── main.css            # Design system, variables, layout, header, footer
│   │   ├── components.css      # Buttons, badges, glass cards, forms, audio wave, stepper
│   │   ├── pages.css           # Page layouts (Hero, split report, tracking, dashboard)
│   │   └── glassmorphism.css   # Glass effects, gradient borders, glowing tags
│   ├── js/
│   │   ├── main.js             # Global utilities, toast notifications, modals, clipboard
│   │   ├── voice_recorder.js   # Web Speech API speech-to-text & audio wave animation
│   │   ├── ai_analyzer.js      # Live AI category/department/priority preview while typing/speaking
│   │   ├── map_picker.js       # Interactive Leaflet map location picker & GPS detection
│   │   ├── tracker.js          # Complaint tracking stepper & citizen feedback
│   │   ├── department_dashboard.js # Table/Kanban switcher & modal controllers
│   │   └── community_dashboard.js  # Chart.js charts & community issues map
│   └── uploads/                # Citizen photos and verified resolution proofs
│
└── templates/
    ├── base.html               # Shared master layout
    ├── index.html              # Home page
    ├── report.html             # Report page (dual type/voice + live AI card)
    ├── report_success.html     # Registration confirmation & unique ID
    ├── track.html              # Citizen tracking & 6-stage stepper
    ├── department_login.html   # Department officer login
    ├── department_dashboard.html # Department officer dashboard
    ├── department_detail.html  # Single complaint deep-dive & SLA simulator
    ├── community_dashboard.html # Community public analytics & charts
    ├── departments_list.html   # Department directory & contacts
    └── about.html              # System architecture & AI pipeline explanation
```
