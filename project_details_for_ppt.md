# Marrow-Find: Comprehensive Project Report for Presentation

This document contains detailed information about every aspect of the Marrow-Find project, structured for creating a high-quality PowerPoint presentation.

---

## 1. Project Overview & Motivation

### Title
**Marrow-Find: Automated Leukemia Detection & Analysis System using Deep Learning**

### Comparison: Traditional vs. Marrow-Find
| Feature | Traditional Diagnosis | Marrow-Find System |
| :--- | :--- | :--- |
| **Method** | Manual Microscope Examination | Automated AI Analysis |
| **Speed** | Slow (Minutes/Hours per slide) | Instant (Seconds) |
| **Consistency** | Subjective, prone to fatigue | Objective, consistent results |
| **Scope** | Classification only | Classification + Explanation + Segmentation |
| **Learning** | Static knowledge | Active Learning (Improves with feedback) |

---

## 2. System Architecture

### Tech Stack
*   **Frontend**: HTML5, CSS3, JavaScript (Jinja2 Templating).
*   **Backend**: Python Flask (Web Server).
*   **Database**: SQLite (Lightweight, serverless storage for user data and history).
*   **AI Engine**: TensorFlow & Keras.
*   **Image Processing**: OpenCV (cv2) & NumPy.
*   **Visualization**: Matplotlib (Heatmaps) & ReportLab (PDF generation).

### Workflow
1.  **User Layer**: Pathologist logs in and uploads a bone marrow smear image.
2.  **Preprocessing Layer**: Image is resized to **224x224 pixels**, converted to array, and normalized (ResNet50 requirements).
3.  **Intelligence Layer**:
    *   **Classifier**: Predicts cell type (Benign, Early, Pre, Pro).
    *   **Explainer (Grad-CAM)**: Generates a heatmap showing *where* the model looked.
    *   **Segmenter**: Counts all cells in the image.
4.  **Storage Layer**: Result is saved to the database.
5.  **Feedback Layer**: If the doctor corrects the label, the database is updated for future retraining.

---

## 3. Core AI Module: Classification

### Model Architecture
*   **Base Model**: **ResNet50** (Residual Network with 50 layers).
*   **Why ResNet50?**: It solves the "vanishing gradient" problem in deep networks using **skip connections**, allowing it to learn very complex features from medical images without performance degradation.
*   **Transfer Learning**: The model was pre-trained on **ImageNet** (generic images) and then **fine-tuned** on the bone marrow dataset.

### Classes Detected
The system classifies cells into 4 stages of maturation:
1.  **Benign**: Healthy cells.
2.  **Early Pre-B**: Early stage of B-cell maturation (potential blast cells).
3.  **Pre-B**: Intermediate stage.
4.  **Pro-B**: Progenitor stage.

---

## 4. Advanced Features (The "Wow" Factor)

### A. Explainable AI (XAI) with Grad-CAM
*   **Problem**: Deep Learning is a "Black Box". Doctors don't trust what they can't understand.
*   **Solution**: **G**radient-weighted **C**lass **A**ctivation **M**apping.
*   **How it works**:
    1.  We take the gradients of the final prediction class.
    2.  We flow them back to the **last convolutional layer** of ResNet50.
    3.  This highlights the pixels that had the highest "weight" in the decision.
*   **Visual Output**: A heatmap (red = high importance, blue = low importance) overlaid on the cell.

### B. Automated Segmentation & Counting
*   **Problem**: Leukemia diagnosis relies on the *ratio* of cells (e.g., Blast count > 20%). Manual counting is tedious.
*   **Solution**: **Watershed Algorithm**.
*   **Process**:
    1.  **Grayscale & Blur**: Remove noise.
    2.  **Otsu's Thresholding**: Convert to binary (black & white).
    3.  **Distance Transform**: Calculate distance of every pixel to the nearest zero pixel (finds the "peaks" or centers of cells).
    4.  **Watershed**: Treats the image like a topological map and "floods" it from the peaks to find boundaries between touching cells.

### C. Active Learning Loop
*   **Concept**: Human-in-the-loop AI.
*   **Mechanism**:
    *   The results page has a "Correct Prediction" form.
    *   If the AI says "Benign" but the Doctor knows it's "Pro-B", they submit the correction.
    *   This is stored in the `history` table (`corrected_label` column).
*   **Utility**: This data is gold for identifying model weaknesses and retraining it to be more accurate.

### D. Generative AI (Data Augmentation)
*   **Problem**: Medical data is scarce. "Pro-B" cells might be 100x rarer than "Benign" cells.
*   **Solution**: **DCGAN** (Deep Convolutional Generative Adversarial Network).
*   **Architecture**:
    *   **Generator**: Takes random noise ($z$) and attempts to create a fake image. Uses `Conv2DTranspose` to upscale.
    *   **Discriminator**: A binary classifier that tries to spot the fakes.
*   **Training**: They train against each other (Minimax Game). The Generator gets better at lying; the Discriminator gets better at spotting lies.
*   **Result**: We can generate unlimited, copyright-free, unique images of rare cell types to balance the dataset.
*   **Training Script**: `train_gan.py` runs this process in the background.

---

## 5. Deployment & Security
*   **Authentication**: Secure login system with hashed passwords using `werkzeug.security`.
*   **Privacy**: Patient data is stored locally (SQLite).
*   **Reliability**: The application includes comprehensive logging (`startup.log`, `gan_training.log`) to monitor health.

---

## 6. Future Scope
1.  **Cloud Deployment**: Moving to AWS for accessibility.
2.  **Mobile App**: Integration with microscope-mounted smartphones.
3.  **Federated Learning**: Collaborating with other hospitals without sharing raw patient data.
