# VidGuard – Deepfake Detection Preprocessing Pipeline

This repository contains the **preprocessing pipeline** for the VidGuard project — a deepfake video detection system.  
It includes dataset indexing, validation, cleaning, folder structuring, and a baseline PyTorch model.

This repo is designed to run both:
- As standalone Python scripts (`.py`)
- As Jupyter Notebooks (`.ipynb`) using `%run` commands

---

## 📁 Project Structure

vidguard/
│
├── preprocessing_scripts/
│ ├── create_csv_from_glob.py
│ ├── check_missing_files.py
│ ├── copy_real_and_fake.py
│ ├── deepfake_starter_kit.py
│
├── notebooks/
│ ├── create_csv_from_glob.ipynb
│ ├── check_missing_files.ipynb
│ ├── copy_real_and_fake.ipynb
│ ├── deepfake_starter_kit.ipynb
│
├── Gobal_metadata.csv # (if included)
├── README.md
