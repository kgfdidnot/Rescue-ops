# RescueOps: Emergency Resource Allocation & Response Simulator

**RescueOps** is an offline-first educational Data Structures and Algorithms (DSA) university project built in Python using Streamlit, SQLite, and Plotly. It simulates an emergency coordination center for a fictional city, demonstrating how core data structures and graph algorithms power real-world triage, dispatch, and routing.

> **Disclaimer:** RescueOps is strictly an educational simulator using fictional locations and simulated incidents. It does **not** connect to real emergency services.

---

## Key Features

- **Command Dashboard:** Live KPIs (Total, Pending, Critical, High, Assigned, Completed, Team Availability & Utilization) and interactive local Plotly charts.
- **Emergency Management:** Full CRUD (Create, Read, Update, Delete) with form validation, duplicate ID prevention, filtering, custom Linear/Binary Search, and custom Sorting (Bubble, Selection, Insertion, Merge, Quick Sort).
- **Priority Management:** Real custom binary Min-Heap Priority Queue (`Critical -> High -> Medium -> Low`) with FIFO tie-breaking for equal priorities.
- **Resource Management:** Team roster management, suitability + Dijkstra distance recommendations, assignment completion/release, and strict double-booking prevention.
- **Route Simulator:** Weighted fictional city road graph with manual BFS, DFS, and Dijkstra's shortest-path implementations, plus live graph editing.
- **DSA Laboratory (22 Topics):** Interactive learning lab for Arrays, Lists, Linked Lists, Stacks, Queues, Priority Queues, Heaps, Hash Tables (Separate Chaining), Binary Trees, BSTs, Graphs, Linear/Binary Search, 5 Sorting Algorithms, BFS, DFS, Dijkstra, and Recursion.
- **Activity History:** Persistent audit trail loaded into a custom LIFO Stack.
- **Reports & Analytics:** Date-range and priority filtering with CSV export.
- **Settings:** SQLite database status inspection and safe demo data reset with confirmation.

---

## Project Structure

```text
RescueOps/
├── main.py                     # Streamlit entry point & sidebar navigation
├── requirements.txt            # Python dependencies
├── README.md                   # Project overview & setup instructions
├── LEARNING_GUIDE.md           # Beginner-friendly code & DSA guide
├── PROJECT_PRESENTATION.md     # Presentation outline & viva Q&A
├── .streamlit/config.toml      # Dark theme & offline config
├── pages/                      # 9 Streamlit UI pages
├── dsa/                        # Custom Data Structures & Search/Sort
├── algorithms/                 # Manual BFS, DFS, Dijkstra
├── database/                   # SQLite schema & demo data seeding
├── services/                   # Business logic & double-booking guards
├── utils/                      # Validators, helpers, offline CSS
├── tests/                      # 23 Pytest unit & integration tests
└── data/                       # Local SQLite database directory
```

---

## How to Run Locally in VS Code

1. Open the `RescueOps` folder in **VS Code**.
2. Open a terminal in VS Code and install dependencies (requires internet once):
   ```bash
   pip install -r requirements.txt
   ```
3. Launch the application:
   ```bash
   streamlit run main.py
   ```
   *(If `streamlit` is not on your Windows PATH, run `python -m streamlit run main.py`.)*
4. Open your browser to `http://localhost:8501`.

---

## Running Automated Tests

Run the full Pytest suite:
```bash
python -m pytest -v
```

---

## Offline Operation

After installing packages once, RescueOps runs **100% offline**:
- All data is stored locally in `data/rescueops.db` (SQLite).
- All charts and graphs are rendered locally by Plotly.
- No external APIs, fonts, CDNs, or online map services are used.

---

## Optional Online Hosting (GitHub + Streamlit Community Cloud)

> **Important Note on SQLite in Cloud Hosting:** Local SQLite files (`data/rescueops.db`) are stored on the server's ephemeral filesystem. On Streamlit Community Cloud, the database may reset when the container restarts or sleeps. For durable cloud persistence, an external database would be needed, whereas local execution on your computer preserves SQLite data permanently.

1. Create a new repository on GitHub (do **not** commit personal passwords or tokens).
2. Push the `RescueOps` folder (`.gitignore` excludes `data/*.db` automatically):
   ```bash
   git init
   git add .
   git commit -m "Initial RescueOps commit"
   git branch -M main
   git remote add origin <your-github-repo-url>
   git push -u origin main
   ```
3. Go to **Streamlit Community Cloud**, sign in with GitHub, select your repository, set the main file path to `main.py`, and click **Deploy**.
