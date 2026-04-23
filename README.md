# 🔬 Marrow-Find

![Marrow-Find Banner](https://img.shields.io/badge/Marrow--Find-AI_Diagnostics-020817?style=for-the-badge&logo=flask&logoColor=38bdf8)
![TensorFlow](https://img.shields.io/badge/TensorFlow-%23FF6F00.svg?style=for-the-badge&logo=TensorFlow&logoColor=white)
![Flask](https://img.shields.io/badge/flask-%23000.svg?style=for-the-badge&logo=flask&logoColor=white)
![SQLite](https://img.shields.io/badge/sqlite-%2307405e.svg?style=for-the-badge&logo=sqlite&logoColor=white)

Marrow-Find is a premium, web-based diagnostic platform designed to assist medical researchers and professionals in classifying bone marrow cell images. Using a robust **ResNet50** deep learning model trained on a specialized cell dataset, it categorizes microscopic images into four distinct classes: **Benign**, **Early Pre-B**, **Pre-B**, and **Pro-B**. 

Beyond accurate classification, Marrow-Find offers an immersive, modern user experience with a sleek **dark-themed glassmorphism** UI, comprehensive record-keeping, search and filter features, an intelligent floating chatbot assistant, and PDF report generation.

---

## ✨ Key Features

- 🔐 **Secure User Authentication:** Register and login securely with password hashing and session-based access control.
- 🖼️ **Interactive Upload Dashboard:** Drag-and-drop image uploading with live client-side image preview and a dynamic, blurred progress overlay.
- 🧠 **AI-Powered Diagnostics:** Powered by TensorFlow Core & ResNet50, generating confidence scores and Grad-CAM visualizations.
- 📜 **Advanced History Tracking:** Browse past scans natively inside the app with real-time text search, diagnostic category filters, deletion support, and badge-styled confidence readouts.
- 📈 **Researcher Profile:** A detailed profile tab featuring user statistics (Total Scans, Most Common Diagnosis, Average Confidence), animated distribution charts, and a timeline of recent activity. Includes an integrated slide-down UI to easily update usernames and passwords.
- 🧾 **Downloadable PDF Reports:** Instantly export detailed diagnostic findings into a clean PDF format using `ReportLab`.
- 💬 **Floating AI Assistant:** Integrated chatbot providing quick, contextual help throughout the application with typing indicators and conversational flow.

---

## 🛠️ Technology Stack

| Layer | Technology |
|---|---|
| **Backend** | Python, Flask, Werkzeug |
| **Deep Learning** | TensorFlow, Keras, ResNet-50 |
| **Database** | SQLite (with auto migrations) |
| **Frontend** | HTML5, Pure Vanilla CSS (Glassmorphism design), JavaScript |
| **Data Viz & Export** | Chart.js, ReportLab (PDF) |

---

## 📋 Dataset Architecture

This platform leverages the **Blood Cells Cancer (ALL) 4-class** dataset from Kaggle, specifically aimed at Acute Lymphoblastic Leukemia diagnostic classification. 

🔗 [Dataset Link on Kaggle](https://www.kaggle.com/datasets/mohammadamireshraghi/blood-cell-cancer-all-4class)

---

## 🚀 Installation & Setup Guide

### 1. Clone the Repository
```bash
git clone 
cd Marrow-Find
```

### 2. Prepare Your Virtual Environment
```bash
python -m venv venv

# On Mac/Linux:
source venv/bin/activate
# On Windows:
venv\Scripts\activate
```

### 3. Install Dependencies
```bash
pip install -r requirements.txt
```

### 4. Setup the Deep Learning Model & Dataset
- **Dataset:** Download the Kaggle dataset from the link above and organize it in a `datasets/` folder if you plan to retrain.
- **Model weight file:** Ensure that your pre-trained model `mymodel2.h5` is placed securely in the `model/` directory.

### 5. Setup the Database
Marrow-Find uses SQLite for lightweight, persistent storage. Wait! You don't need to do anything manual. Running `app.py` for the first time will automatically trigger our migration scripts, setting up the tables (`users` and `history`) and adding any newly introduced columns seamlessly.

### 6. Run the Application
```bash
python app.py
```

### 7. Access the App
Open your favorite web browser and navigate to:
```text
http://127.0.0.1:5000
```

---

## 📁 Project Structure

```text
Marrow-Find/
├── app.py                # Core Flask application, routing, and DB logic
├── requirements.txt      # Python dependencies
├── README.md             # Project documentation
├── utils/
│   ├── gradcam.py        # GradCAM visualization tool
│   └── segmentation.py   # Watershed segmentation utilities
├── model/
│   └── mymodel2.h5       # Pre-trained ResNet50 Keras model
├── static/
│   ├── css/
│   │   └── style.css     # Global Glassmorphism CSS variables & base styles
│   ├── uploads/          # Temporary storage for user-uploaded images
│   ├── output/           # Output directory for GradCAM images
│   └── chat.js           # Logic for the floating AI Chatbot Assistant
└── templates/
    ├── base.html         # Global wrapper, Navbar & Chatbot HTML layout
    ├── index.html        # Landing page
    ├── login.html        # User Authentication Input
    ├── register.html     # User Account Creation
    ├── dashboard.html    # Drag & drop diagnostic upload station
    ├── result.html       # Individual Scan Result & Diagnostic details
    ├── history.html      # Search, filter, and view historical scan data
    ├── profile.html      # User analytics, diagnostic distributions, edit credentials
    └── about.html        # Project & Creator descriptions
```

---

## 📄 License & Authorship

**Marrow-Find** has been extensively redesigned, modernized, and expanded from a basic framework into its current premium state by **Parise Chaitanya Krishna Sandeep**.

This project is open-source and available under the [MIT License](LICENSE). 
