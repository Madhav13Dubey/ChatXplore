# 🌟  ChatDetective Features:
- 📊 Interactive Chat Statistics
- 😊 Emoji Usage Breakdown  
- 👥 Top Contact Analysis
- 📅 Message Activity Trends

---


Welcome to the **Python base ChatDetective Project**, a sleek and insightful tool designed to transform your raw chat exports into meaningful, easy-to-understand visualizations.
This project highlights key communication patterns from your personal or group chats through intuitive charts and summarier

## 📌 Project Highlights

### 1️⃣ Interactive Chat Statistics

Analyze your messaging habits with detailed stats including:

- 📩 Total Messages, Words, Media and Link Shared
- 📆 Daily, Weekly, and Monthly Message Trends
- ⏰ Active Hours and Peak Chatting Times
- 🧑‍💼👑 Top Active Users
- ☁️📝 Word Cloud of Frequently Used Words

  📈 Gain a comprehensive overview of your texting behavior with clean, visually appealing charts that bring your chat data to life.


---

### 2️⃣ Emoji Usage Breakdown

Explore your favorite emojis and emotional expressions with:

- 😄📊 Emoji Frequency Analysis
- 🎭 Emoji Usage Trends Over Time
- 😊 Most Popular Emojis in Chats


🧠💬 Understand the emotional tone of your conversations with clear, beautiful emoji analytics.

---

### 3️⃣ Contact Analysis

Discover who you interact with the most by:

- 👥📊 Top Users by Message Volume
- 📆📈 Message Trends Over Time (Daily, Weekly, Monthly)
- 🗺️🔥 Weekly Activity Heatmap


🔍 Identify your closest connections and group dynamics effortlessly through beautiful user-wise insights.
---

### 4️⃣ Message Activity Trends

Track your chat activity patterns through:

- ⏰📈  Heatmaps and timelines showing message distribution
- 📊📌 Insights on busy days and quiet periods
- 🖼️🔗 Media & Link Sharing Analysis


🧠✨ See when and how you engage most in your chats to better understand your digital social life.

---

#### 🛠️ Tech Stack

| 🧩 Component   | 🔧 Description                                 |
| -------------- | ---------------------------------------------- |
| **Python**     | Core language used for logic and data handling |
| **React + Vite** | Frontend UI (Recharts for charts)            |
| **Starlette**  | Lightweight API serving the analysis as JSON   |
| **pandas**     | Data manipulation and analysis                 |
| **matplotlib** | Plotting library for static, animated graphs   |
| **seaborn**    | Beautiful statistical data visualization       |
| **wordcloud**  | Generates visual word clouds from text         |
| **emoji**      | For emoji detection and frequency analysis     |
| **re** (Regex) | Parsing chat format from exported .txt file    |


📁 This project is built using Python and data visualization libraries, focusing on clean design and user-friendly interaction.

---

## 🚀 Run Locally

ChatDetective is a **React** app (`frontend/`) backed by a small **Python** API (`server.py`) that reuses `preprocessor.py` and `helper.py` for the analysis. Everything runs on your machine; your chat never leaves it.

### Prerequisites

- **Python 3.10+**
- **Node.js 18+** (includes `npm`)

### 1. Install the Python dependencies

From the project root:

```powershell
python -m pip install -r requirements.txt
```

### 2. Build the frontend (one time)

```powershell
cd frontend
npm install
npm run build
cd ..
```

### 3. Start the app

```powershell
python -m uvicorn server:app --port 8000
```

Open **http://localhost:8000**, upload your extracted chat `.txt` file, pick a person (or **Overall**) and click **Show analysis**.

> Re-run `npm run build` after changing anything inside `frontend/`.

### Development mode (live reload)

Run the API and the Vite dev server in two terminals:

```powershell
python -m uvicorn server:app --port 8000
```

```powershell
cd frontend
npm run dev
```

Then open **http://localhost:5173** (it proxies `/api` to port 8000).

### Troubleshooting

| Problem | Fix |
| ------- | --- |
| `pip` / `streamlit` blocked on Windows | Use `python -m pip ...` and `python -m uvicorn ...` instead |
| Page shows "Not Found" | The frontend isn't built yet. Run `npm run build` inside `frontend/` |
| Port 8000 already in use | Use another port, e.g. `--port 8001` (and update `vite.config.js` if using dev mode) |
| "Please choose the extracted .txt file" | Upload the `.txt`, not the `.zip` |

### Project structure

```
ChatXplore/
├── server.py          # JSON API + serves frontend/dist
├── helper.py          # analysis functions
├── preprocessor.py    # parses the WhatsApp export
├── requirements.txt
└── frontend/          # React + Vite UI
```

## 📱 How to Export a WhatsApp Chat

1. Open the group (or individual) chat in WhatsApp.
2. Tap the **three dots** (⋮) at the top right.
3. Go to **More** → **Export chat**.
4. Choose **Without media**.
5. WhatsApp gives you a **zipped file** — **extract it** to get the `.txt` file.

> ⚠️ Upload only the extracted `.txt` file to the app, **not the `.zip`**.

---

#### Snapshots

Get a visual tour of the analyzer in action! These snapshots showcase how the project looks, feels, and functions 

## Front End View
   
![Screenshot](https://github.com/Madhav13Dubey/ChatXplore/blob/530955bed051bec8d2c85a8753f219b78c367123/images/FrontEnd%20View.png?raw=true)

## Top Statistics

![Screenshots](https://github.com/Madhav13Dubey/ChatXplore/blob/530955bed051bec8d2c85a8753f219b78c367123/images/Top%20Statistics.png)

## Monthly Timeline Report

![Screenshots](https://github.com/Madhav13Dubey/ChatXplore/blob/530955bed051bec8d2c85a8753f219b78c367123/images/Monthly%20Timeline%20Report.png)

## Daily Timeline Report

![Screenshots](https://github.com/Madhav13Dubey/ChatXplore/blob/530955bed051bec8d2c85a8753f219b78c367123/images/Daily%20Timeline%20Report.png)

## Activity Map For Both Day & Month

![Screenshots](https://github.com/Madhav13Dubey/ChatXplore/blob/530955bed051bec8d2c85a8753f219b78c367123/images/Activity%20Map%20for%20both%20Day%20and%20Month.png)

## Weekly Activity Map

![Screenshots](https://github.com/Madhav13Dubey/ChatXplore/blob/530955bed051bec8d2c85a8753f219b78c367123/images/Weekly%20Activity%20Map.png)

## Emoji Analysis 

![Screenshots](https://github.com/Madhav13Dubey/ChatXplore/blob/530955bed051bec8d2c85a8753f219b78c367123/images/Emoji%20Analysis.png)








