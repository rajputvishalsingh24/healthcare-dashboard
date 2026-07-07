# 🩺 Healthcare Analytics Dashboard

A Streamlit dashboard for exploring patient health data — built in a **blue & black** theme.

## Features

- 📁 **Patient data upload** — upload any CSV of patient records (or use the built-in demo dataset)
- 👥 **Age distribution** — histogram + age-group breakdown
- 🦠 **Disease distribution** — condition frequency, top conditions, disease-by-gender breakdown
- ⚖️ **BMI analysis** — distribution, BMI categories, BMI vs. Age scatter
- ❤️ **Blood pressure analysis** — systolic/diastolic scatter, BP categories, BP by age group
- ⚧ **Gender analysis** — gender split and average health metrics by gender
- 📊 **KPI cards** — total patients, average age, gender split, average BMI, average BP, most common condition
- 🎛️ **Sidebar filters** — filter by age range, gender, and disease
- ⬇️ **Download filtered data** as CSV

## Project Structure

```
healthcare-dashboard/
├── app.py                     # Main Streamlit application
├── generate_sample_data.py    # Script to (re)generate the demo dataset
├── sample_data/
│   └── patients.csv           # Demo dataset (500 synthetic patients)
├── requirements.txt
├── .gitignore
├── .streamlit/
│   └── config.toml            # Blue & black theme configuration
└── README.md
```

## Run locally (VS Code / terminal)

1. **Clone or open the project folder** in VS Code.

2. **Create a virtual environment** (recommended):
   ```bash
   python -m venv venv
   ```
   Activate it:
   - Windows: `venv\Scripts\activate`
   - macOS/Linux: `source venv/bin/activate`

3. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

4. **Run the app**:
   ```bash
   streamlit run app.py
   ```

5. Your browser will open at `http://localhost:8501`. Check **"Use sample demo dataset"**
   in the sidebar to explore immediately, or upload your own CSV.

## Expected CSV columns

The app auto-detects common column name variants (case-insensitive), so your file doesn't need
exact names. It looks for:

| Data | Recognized column names |
|---|---|
| Age | `Age` |
| Gender | `Gender`, `Sex` |
| Disease / Condition | `Disease`, `Diagnosis`, `Condition`, `Illness` |
| BMI | `BMI`, `Body Mass Index` (or derived from `Height` + `Weight`) |
| Blood Pressure | `Systolic_BP` + `Diastolic_BP`, or a single `Blood_Pressure` column like `120/80` |

Any additional columns in your CSV are preserved and shown in the **Raw Data** tab.

## Deploy for free with Streamlit Community Cloud (GitHub)

1. **Push this project to a new GitHub repository**:
   ```bash
   git init
   git add .
   git commit -m "Initial commit: Healthcare Analytics Dashboard"
   git branch -M main
   git remote add origin https://github.com/<your-username>/<your-repo>.git
   git push -u origin main
   ```

2. Go to **[share.streamlit.io](https://share.streamlit.io)** and sign in with GitHub.

3. Click **"New app"**, select your repository, branch (`main`), and set the main file path to:
   ```
   app.py
   ```

4. Click **Deploy**. Streamlit Cloud will automatically read `requirements.txt` and
   `.streamlit/config.toml` (for the blue & black theme) — no extra configuration needed.

5. Your dashboard will be live at a public URL like:
   ```
   https://<your-app-name>.streamlit.app
   ```

### Notes for GitHub / cloud deployment
- The `sample_data/patients.csv` file is committed to the repo so the demo dataset works
  out-of-the-box on Streamlit Cloud too.
- No secrets or API keys are required — everything runs on the uploaded CSV in-memory.
- If you regenerate the sample data, run `python generate_sample_data.py` locally, then
  commit the updated `sample_data/patients.csv`.

## Tech stack

- [Streamlit](https://streamlit.io/) — UI framework
- [Pandas](https://pandas.pydata.org/) / [NumPy](https://numpy.org/) — data processing
- [Plotly](https://plotly.com/python/) — interactive charts
