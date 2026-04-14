# 🎓 Smart Attendance System using Face Recognition

A **Python-based automated attendance system** that uses AI face recognition to detect and identify students in real time, marking their attendance without any manual input.

> Built with: Python · OpenCV · face_recognition · Streamlit · SQLite

---

## 📁 Project Structure

```
smart_attendance_system/
│
├── main.py                     # ← Entry point. Run this with Streamlit
├── face_recognition_module.py  # Face encoding, detection & recognition engine
├── attendance.py               # Attendance session logic & CSV export
├── database.py                 # SQLite CRUD operations
├── ui.py                       # All Streamlit UI pages/components
├── requirements.txt            # Python dependencies
├── attendance_system.db        # SQLite database (auto-created on first run)
│
├── .streamlit/
│   └── config.toml             # Streamlit theme and server settings
│
└── sample_data/
    └── setup_sample.py         # Seed DB with demo students & attendance
```

---

## ⚙️ Prerequisites

- Python **3.10 or higher**
- `pip` package manager
- A **webcam** (built-in or USB)
- `cmake` and `dlib` dependencies for face_recognition

---

## 🚀 Installation & Setup

### Step 1 — Clone or Download the Project

```bash
# If using git
git clone https://github.com/yourname/smart_attendance_system.git
cd smart_attendance_system

# Or extract the ZIP file and navigate to the folder
cd smart_attendance_system
```

### Step 2 — Create a Virtual Environment (recommended)

```bash
# Windows
python -m venv venv
venv\Scripts\activate

# macOS / Linux
python3 -m venv venv
source venv/bin/activate
```

### Step 3 — Install dlib (required by face_recognition)

> `dlib` is a C++ library and requires build tools. Choose the method for your OS.

**Windows:**
```bash
pip install cmake
pip install dlib
```
> If the above fails, download a prebuilt wheel from:
> https://github.com/z-mahmud22/Dlib_Windows_Python3.x

**macOS:**
```bash
brew install cmake
pip install dlib
```

**Ubuntu / Debian Linux:**
```bash
sudo apt-get update
sudo apt-get install -y cmake build-essential libopenblas-dev liblapack-dev
pip install dlib
```

### Step 4 — Install All Python Dependencies

```bash
pip install -r requirements.txt
```

### Step 5 — (Optional) Seed with Sample Data

To see the dashboard with demo data immediately:

```bash
python sample_data/setup_sample.py
```

This will add 8 sample students and 7 days of attendance history.
> Note: Sample face encodings are synthetic — they won't match real faces.
> Register real students separately for actual recognition.

### Step 6 — Run the Application

```bash
streamlit run main.py
```

Then open your browser to: **http://localhost:8501**

---

## 🖥️ Features Walkthrough

### 1. Register a Student
- Go to **Register Student** in the sidebar
- Enter the student's **ID** (e.g., `CS2024001`) and **Full Name**
- Choose **Upload Photo** or **Use Webcam**
- Click **Register Student**

### 2. Take Attendance (Live)
- Go to **Live Attendance**
- Allow browser camera access
- Hold the student's face in frame
- System detects and marks attendance automatically
- Same student won't be marked twice on the same day

### 3. View Dashboard
- Go to **Dashboard**
- View stats: total students, present today, total records
- Filter by date or student
- See bar chart of attendance per student

### 4. Download Reports
- In Dashboard → **By Date** tab: download CSV for a specific date
- In Dashboard → **All Records** tab: download complete history

---

## 🔧 Configuration

Edit `.streamlit/config.toml` to change:
- **Theme colors** (primaryColor, backgroundColor)
- **Server port** (default: 8501)

Edit `face_recognition_module.py` to tune:
- **`tolerance`** in `recognize_faces_in_frame()` — lower = stricter (default: 0.5)
- **Camera index** — change `camera_index=0` if using a secondary camera

---

## 🐛 Troubleshooting

| Problem | Solution |
|---|---|
| `dlib` install fails | Install CMake first; use prebuilt wheel on Windows |
| Camera not detected | Check `test_camera()` returns True; try `camera_index=1` |
| Face not detected | Improve lighting; use a front-facing, clear photo |
| `No module named face_recognition` | Run `pip install face_recognition` |
| App doesn't load | Ensure you're in the project folder and venv is active |

---

## 📦 Create a ZIP File

```bash
# On macOS/Linux
zip -r smart_attendance_system.zip smart_attendance_system/ \
    --exclude "*.pyc" \
    --exclude "*/__pycache__/*" \
    --exclude "*/venv/*" \
    --exclude "*.db"

# On Windows (PowerShell)
Compress-Archive -Path smart_attendance_system -DestinationPath smart_attendance_system.zip
```

---

## 🧠 How It Works

```
Webcam Frame
     │
     ▼
OpenCV reads frame
     │
     ▼
face_recognition detects face locations (HOG model)
     │
     ▼
128-dimensional face encoding generated
     │
     ▼
Compare with stored encodings (Euclidean distance)
     │
     ├── Distance ≤ 0.5  →  Match found  →  Mark attendance in SQLite
     │
     └── Distance > 0.5  →  Unknown face
```

---

## 📚 Tech Stack

| Layer | Technology |
|---|---|
| Language | Python 3.10+ |
| Face Detection | face_recognition (dlib HOG + CNN) |
| Image Processing | OpenCV 4.x |
| Frontend UI | Streamlit |
| Database | SQLite (built-in) |
| Data Handling | Pandas, NumPy |

---

## 👨‍💻 Developed By

Smart Attendance System — Final Year Project  
Computer Science & Engineering  
Academic Year 2024–25
