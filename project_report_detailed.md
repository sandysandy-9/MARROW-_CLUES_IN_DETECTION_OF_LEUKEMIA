# Marrow-Find: A Comprehensive Report on Automated Leukemia Detection

## 1. Introduction

Acute Lymphoblastic Leukemia (ALL) is a type of cancer of the blood and bone marrow that affects white blood cells. It is the most common childhood cancer and progresses rapidly, making early and accurate diagnosis critical for patient survival. Traditional diagnosis involves the manual examination of bone marrow smears under a microscope by hematologists. This process is time-consuming, labor-intensive, and subject to inter-observer variability, where different experts might classify the same cell differently based on fatigue or experience level.

**Marrow-Find** is an advanced automated diagnostic assistant designed to address these challenges. By leveraging state-of-the-art Deep Learning (DL) and Computer Vision techniques, the system provides instant, consistent, and explainable classifications of bone marrow cells. Unlike simple "black box" AI classifiers, Marrow-Find integrates a holistic suite of tools: Explainable AI (XAI) for trust, automated segmentation for quantitative analysis, active learning for continuous improvement, and Generative Adversarial Networks (GANs) to solve the chronic problem of medical data scarcity. This report details the architecture, methodology, and innovative features of the Marrow-Find system.

---

## 2. Literature Survey & Background

To build a robust system, we analyzed several cutting-edge technologies in the domain of medical image analysis.

**ResNet50 for Classification**:
Research indicates that deep Convolutional Neural Networks (CNNs) are superior for medical image classification. Specifically, **ResNet50** (Residual Network with 50 layers) was chosen for its ability to train very deep networks without the "vanishing gradient" problem. By using skip connections, ResNet50 can learn intricate hierarchical features—from simple edges to complex cellular textures—making it highly effective for distinguishing subtle differences between benign and malignant blasts. Studies have shown ResNet50 achieving accuracies exceeding 99% in similar histopathological tasks, outperforming older architectures like AlexNet.

**Explainability with Grad-CAM**:
A major barrier to AI adoption in healthcare is the "Black Box" nature of Deep Learning. Clinicians are hesitant to trust a prediction without understanding the rationale. **Gradient-weighted Class Activation Mapping (Grad-CAM)** addresses this by generating a coarse localization map highlighting the important regions in the image for predicting the concept. In our context, this allows the doctor to verify if the model is looking at the cell nucleus (correct) or background artifacts (incorrect), thereby fostering trust and enabling collaborative diagnosis.

**Data Augmentation via DCGAN**:
One of the most persistent challenges in medical AI is class imbalance. Malignant cells, specifically rare subtypes like "Pro-B" cells, are significantly fewer than healthy cells in datasets. Standard augmentation (rotation, flipping) is limited. **Deep Convolutional Generative Adversarial Networks (DCGANs)** offer a breakthrough solution by learning the underlying distribution of the data to generate entirely new, synthetic, yet realistic images of rare cells. This balances the dataset and prevents the classifier from becoming biased toward the majority class.

---

## 3. System Architecture & Methodology

The Marrow-Find system is built on a modular architecture comprising five key components:

### A. Data Preprocessing & Input
The system accepts high-resolution microscopic images of bone marrow smears. These images undergo rigorous preprocessing:
1.  **Resizing**: All images are standardized to **224x224 pixels** to match the input requirements of the ResNet50 architecture.
2.  **Normalization**: Pixel values are scaled to the range [-1, 1] or normalized based on ImageNet statistics to ensure faster convergence during model inference.
3.  **Encoding**: Class labels (Benign, Early, Pre, Pro) are encoded into numerical vectors using a Label Encoder.

### B. Core Classification Engine
The heart of the system is a **ResNet50** model, pre-trained on the ImageNet dataset (Transfer Learning) and fine-tuned on the Blood Cells Cancer (ALL) dataset. The model's final fully connected layer utilizes a **Softmax** activation function to output a probability distribution across the four classes. The class with the highest probability is presented as the prediction. The use of Transfer Learning allows the model to leverage generic feature extractors (like edge detectors) learned from millions of unrelated images, significantly reducing the data and time required to achieve high accuracy on the specific leukemia task.

### C. Explainable AI Module
To provide transparency, we integrated a dedicated **Grad-CAM module** (`utils/gradcam.py`). Upon making a prediction, the system computes the gradient of the predicted class score with respect to the feature maps of the last convolutional layer (`conv5_block3_out`). These gradients are pooled to obtain importance weights, which are then combined with the feature maps to generate a heatmap. This heatmap is superimposed onto the original image using OpenCV, visualizing the "attention" of the model.

### D. Automated Cell Segmentation
For quantitative analysis, the system employs the **Watershed Algorithm**. This non-learning-based computer vision technique treats the image pixel intensity as a topographical surface.
1.  **Preparation**: The image is converted to grayscale and blurred to verify noise.
2.  **Thresholding**: Otsu's method is used to create a binary mask, separating cells from the background.
3.  **Distance Transform**: We calculate the distance of every foreground pixel to the background. The peaks of this distance map represent the centers of the cells.
4.  **Flooding**: The algorithm "floods" the surface from these markers. Steps where the "water" from distinct markers meets form the boundaries of the cells.
This feature allows for the automated counting of cells in a field of view, simulating a Complete Blood Count (CBC) report.

### E. Generative AI (GenAI) Pipeline
To handle data scarcity, we implemented a custom **DCGAN** (`utils/gan.py`, `train_gan.py`). 
*   **The Generator**: A neural network that takes a 100-dimensional random noise vector and upsamples it using Transposed Convolution layers (`Conv2DTranspose`) to creating a 224x224x3 RGB image. It aims to fool the discriminator.
*   **The Discriminator**: A standard CNN that classifies images as "Real" (from the dataset) or "Fake" (from the generator).
These two networks play a minimax game, improving together over epochs. The system includes a dashboard where users can trigger training and view generated synthetic samples, which can be added to the training set to improve robustness.

---

## 4. Implementation Details

The application is a full-stack web platform:
*   **Backend**: Built with **Python Flask**, ensuring lightweight and efficient handling of HTTP requests, image uploads, and model inference.
*   **Database**: **SQLite** is used to store user credentials, active sessions, and a comprehensive history of diagnoses. A crucial component of our "Active Learning" phase is the `corrected_label` field, which stores expert corrections to model predictions.
*   **Frontend**: Developed using **HTML5, CSS3, and Jinja2**, providing a responsive interface for doctors to upload images, view heatmaps, and download PDF reports generated via `ReportLab`.
*   **Concurrency**: The GAN training process is decoupled from the main web server using Python's `subprocess` module, ensuring that heavy training tasks do not block the user interface.

---

## 5. Conclusion & Future Scope

**Marrow-Find** successfully demonstrates that AI can be more than just a classifier; it can be a transparent, collaborative partner in medical diagnosis. By integrating Explainability (Grad-CAM), Quantification (Segmentation), and Adaptability (Active Learning/GANs), the system addresses the primary hurdles of trust, workload, and data scarcity in modern hematology.

**Future iterations** of this project will focus on:
1.  **Cloud Deployment**: deploying the Flask application to cloud platforms like AWS or Azure for accessibility across multiple hospitals.
2.  **Real-time Analysis**: Integrating the model directly with digital microscopes for live video feed analysis.
3.  **Federated Learning**: Enabling the model to learn from data across different institutions without compromising patient privacy by keeping the data local.
