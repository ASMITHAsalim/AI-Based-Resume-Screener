# AI-Based-Resume-Screener
AI-based Resume Screener that ranks PDF resumes against a job description using skill matching, TF-IDF and cosine similarity. Built with Python and Streamlit.

## Features
- Upload multiple PDF resumes
- Match score and ranking
- Matched and missing skills
- Dark theme with sky blue accents

## Tech Stack
Python, Streamlit, scikit-learn, pdfplumber

## How it works
Score = 70% skill match + 30% text similarity (TF-IDF + cosine similarity)

## Run locally
    pip install -r requirements.txt
    streamlit run app.py

## Limitations
- Detects only skills in a predefined list
- Cannot read scanned (image) resumes

## Author
Asmitha Jasmine K
B.Tech AI&DS, Erode Sengunthar Engineering College
