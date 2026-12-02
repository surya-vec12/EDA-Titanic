# Exploratory Data Analysis (EDA) on Titanic

**InternCircle – Data Science & AI | Project 01**

## About
This project uses Python, Pandas and Seaborn to explore the Titanic passenger dataset. It inspects the data, handles missing values, checks duplicates, and compares survival rates by sex, passenger class and age group.

## Research questions
1. Did women survive at a higher rate than men?
2. Did passenger class affect the survival rate?
3. How did survival rates differ across age groups?

## Project structure
```text
titanic-eda-project/
├── titanic_eda.ipynb
├── findings_summary.md
├── requirements.txt
├── .gitignore
└── README.md
```

## Requirements
- Python 3.10 or later
- Jupyter Notebook
- pandas
- numpy
- matplotlib
- seaborn

## Run locally
1. Install Python 3.10 or later.
2. Clone or download this repository.
3. Open a terminal in the project folder.
4. Create and activate a virtual environment (recommended).
5. Install the dependencies:
   ```bash
   pip install -r requirements.txt
   ```
6. Start Jupyter:
   ```bash
   jupyter notebook
   ```
7. Open `titanic_eda.ipynb` and choose **Kernel → Restart & Run All**.

The notebook loads the Titanic dataset with `sns.load_dataset('titanic')`. An internet connection may be needed the first time the dataset is downloaded.

## Analysis performed
- Data inspection using `shape`, `head()`, `info()` and `describe()`
- Missing-value inspection using `isna().sum()`
- Age imputation using median age grouped by passenger class and sex
- Embarked imputation using the most common value
- Removal of the mostly-empty `deck` column, as specified in the project guide
- Duplicate-row count and data-type inspection
- Survival-rate aggregation by sex, passenger class and age band
- Charts and numerical findings

## Dataset
The Titanic dataset is loaded from Seaborn's built-in dataset collection. The notebook does not include a separate CSV file.

## Submission note
Run all notebook cells, check that the outputs and charts are visible, and update `findings_summary.md` with the three numerical findings printed by the notebook before submitting.
