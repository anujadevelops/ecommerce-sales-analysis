
# 📊 E-Commerce Sales Intelligence Platform

**E-Commerce Sales Intelligence Platform** is an interactive data analytics application designed to transform raw retail transaction data into meaningful business insights. Built using Python, SQL, and Streamlit, the platform processes over one million retail transaction records to analyse sales performance, customer purchasing behaviour, product trends, and unusual transaction patterns.

The system combines data cleaning, structured database management, SQL-based analytics, and interactive visualisation to help users explore business performance through an intuitive dashboard.

---

## ✨ Core Features

### 1. 📈 Interactive Sales Analytics Dashboard

* **Business Performance Metrics:** Displays key performance indicators, including total revenue, total orders, identified customers, items sold, and average order value.
* **Revenue Trend Analysis:** Tracks monthly revenue patterns using interactive Plotly visualisations.
* **Month-over-Month Growth:** Calculates monthly revenue growth to highlight changes in sales performance.
* **Dynamic Filtering:** Allows users to filter analytics by date range and country.
* **Automated Business Insights:** Highlights the highest-revenue month, average monthly revenue, and strongest monthly growth.

### 2. 👥 Customer Intelligence & RFM Segmentation

* **RFM Analysis:** Evaluates customer behaviour using Recency, Frequency, and Monetary value.
* **Customer Segmentation:** Classifies customers into six segments:
  * Champions
  * Loyal Customers
  * Potential Loyalists
  * At Risk
  * Lost Customers
  * Need Attention
* **Customer Value Analysis:** Identifies high-value customers based on historical purchasing activity.
* **Visual Segmentation:** Uses interactive charts to display customer distribution across different segments.
* **Business Recommendations:** Provides suggested actions for improving customer retention and engagement.

### 3. 🛍️ Product Performance Intelligence

* **Product Revenue Analysis:** Identifies products generating the highest recorded sales revenue.
* **Quantity-Based Analysis:** Highlights products with the highest sales volume.
* **Product Performance Comparison:** Compares revenue and quantity sold across products.
* **Product-Level Insights:** Displays product counts, revenue contribution, and units sold.
* **Interactive Visualisations:** Uses horizontal bar charts and detailed performance tables.

### 4. 🚨 Sales Anomaly Detection

* **Transaction-Level Analysis:** Aggregates individual product records into invoice-level transactions.
* **Statistical Outlier Detection:** Applies the Interquartile Range (IQR) method to identify unusually high transaction values.
* **Multiple Detection Patterns:** Analyses unusual patterns in:
  * Transaction revenue
  * Quantity purchased
  * Number of product lines
* **Anomaly Classification:** Groups flagged transactions into Single Pattern and Multiple Patterns.
* **Transaction Investigation:** Allows users to filter and inspect potentially unusual transactions.
* **Threshold Analysis:** Displays statistical upper thresholds used by the detection system.

**Note:** Statistical outliers are not automatically fraudulent transactions or incorrect records. They are flagged for further investigation.

---

## 🛠️ Tech Stack

* **Programming Language:** Python
* **Data Processing:** Pandas, NumPy
* **Database:** SQLite
* **Database Connectivity:** SQLAlchemy
* **Query Language:** SQL
* **Dashboard Framework:** Streamlit
* **Data Visualisation:** Plotly
* **Testing:** Pytest
* **Development Environment:** Visual Studio Code
* **Version Control:** Git & GitHub

---

## 🏗️ System Architecture

The project follows a structured data processing and analytics workflow:

1. **Data Acquisition:** Loads the Online Retail II dataset from Excel files.
2. **Data Cleaning:** Removes duplicate records, cancellation invoices, invalid quantities, and non-positive prices.
3. **Data Transformation:** Calculates transaction revenue and prepares separate sales and product datasets.
4. **Database Storage:** Stores processed datasets in SQLite tables using SQLAlchemy.
5. **SQL Analytics:** Executes queries for sales metrics, customer analysis, product performance, and transaction-level analysis.
6. **Dashboard Visualisation:** Presents the results through interactive Streamlit components and Plotly charts.

**Workflow:**

Excel Dataset → Python & Pandas → Data Cleaning → SQLite Database → SQL Queries → Streamlit Dashboard

---

## 📂 Project Structure

```text
ecommerce-sales-analysis/
│
├── app/
│   └── app.py
│
├── data/
│   ├── raw/
│   │   └── online_retail_II.xlsx
│   └── processed/
│
├── database/
│   ├── bootstrap.py
│   ├── db_manager.py
│   ├── queries.py
│   └── ecommerce.db
│
├── notebooks/
│   └── 01_data_understanding.ipynb
│
├── scripts/
│   ├── build_database.py
│   └── validate_metrics.py
│
├── src/
│   └── data_processing.py
│
├── tests/
│   └── test_queries.py
│
├── .gitignore
├── requirements.txt
└── README.md
```

**Note:** The raw dataset, SQLite database, and database ZIP archive are not committed directly to the Git repository. The prebuilt database is distributed separately through GitHub Releases.

---

## 📊 Dataset Information

**Dataset:** Online Retail II

**Source:** UCI Machine Learning Repository

**Dataset Link:** https://archive.ics.uci.edu/dataset/502/online+retail+ii

**Dataset Creator:** Daqing Chen

The dataset contains historical online retail transactions from a UK-based online retailer.

* **Original Records:** 1,067,371
* **Final Sales Records:** 1,007,913
* **Final Product Records:** 1,003,796
* **Unique Orders:** 40,077
* **Identified Customers:** 5,878
* **Unique Product Stock Codes:** 4,913
* **Countries:** 43

*Identified customers refers to customers with available Customer IDs. Transactions with missing Customer IDs are retained in the sales dataset.*

### Data Processing

The following operations are performed during preprocessing:

* Combines records from both yearly Excel sheets.
* Removes duplicate transactions.
* Excludes cancellation invoices beginning with the letter C.
* Removes records with non-positive quantities or prices.
* Removes records with missing product descriptions.
* Calculates revenue using:

  `Revenue = Quantity × Price`

* Creates a separate product dataset by excluding selected non-product stock codes (`M`, `m`, `DOT`, `POST`).
* Converts customer identifiers into nullable integer values.
* Extracts month information for time-based analysis.

### Database Tables

* **sales:** Contains cleaned positive-sales transaction records, including selected non-product transaction entries.
* **products:** Contains filtered product transaction records used for product-level analysis.

The two tables have different record counts and revenue totals because the product dataset excludes selected stock codes.

---

## 🧪 Testing

The project includes automated tests using **Pytest** to verify important database and analytical operations.

Current test coverage includes:

* Overview metrics
* Transaction-level data
* Product performance analysis
* RFM customer segmentation
* Transaction anomaly detection
* RFM analysis with fewer than five customers
* Filter options with an empty database
* Anomaly detection with fewer than five transactions

**Latest Test Result:**

`8 passed`

Run the test suite using:

```bash
python -m pytest tests/ -v
```

Additional Python syntax validation was performed on the application and database modules.

---

## 🚀 Local Installation & Setup

### 1. Clone the Repository

```bash
git clone https://github.com/anujadevelops/ecommerce-sales-analysis.git
cd ecommerce-sales-analysis
```

### 2. Create a Virtual Environment

```bash
python -m venv .venv
```

### 3. Activate the Virtual Environment

**Windows PowerShell:**

```powershell
.\.venv\Scripts\Activate.ps1
```

**macOS / Linux:**

```bash
source .venv/bin/activate
```

### 4. Install Dependencies

```bash
pip install -r requirements.txt
```

### 5. Prepare the SQLite Database

**Option A: Use the prebuilt database (recommended)**

The project includes a database bootstrap mechanism through `database/bootstrap.py`.

When the application starts, the bootstrap module checks whether a valid SQLite database is available. If the database is missing or invalid, it downloads the prebuilt database archive from the project's GitHub Release, validates the archive and database, and installs the database.

Download the database:

https://github.com/anujadevelops/ecommerce-sales-analysis/releases/download/v1.0.0/ecommerce-db.zip

**Option B: Build the database from the original dataset**

Download the Online Retail II dataset from:

https://archive.ics.uci.edu/dataset/502/online+retail+ii

Place the downloaded Excel file inside:

```text
data/raw/online_retail_II.xlsx
```

Run the database-building script from the project root:

```bash
python -m scripts.build_database
```

This automatically processes the raw dataset, prepares the sales and product datasets, and saves them into the SQLite database.

### 6. Launch the Dashboard

```bash
python -m streamlit run app/app.py
```

The application will open in your browser at:

`http://localhost:8501`

---

## ⚠️ Important Data Limitations

* The dataset contains historical transactions and does not provide real-time retail data.
* Revenue represents filtered positive-sales transactions, not net revenue or profit.
* Product cost information is unavailable; therefore, profit margins and profitability are not calculated.
* Transactions without Customer IDs are retained but excluded from identified-customer analysis.
* Customer segmentation is based on the project's RFM scoring rules and should not be treated as a universal classification.
* The anomaly detection module identifies statistical outliers using the IQR method. Flagged transactions require further investigation.
* Anomaly thresholds are recalculated based on the selected transaction population and may change when dashboard filters are applied.
* December 2011 contains incomplete monthly data because the dataset ends on December 9, 2011.
* Product-level analysis excludes selected non-product stock codes; it does not represent a fully verified product catalogue.

---

## 🔮 Future Enhancements

* Predictive sales forecasting using machine learning.
* Advanced customer lifetime value analysis.
* Product recommendation system.
* Improved anomaly detection using machine learning models.
* Natural-language querying of business data.
* Cloud deployment and performance optimisation.

---

## 📚 Dataset Citation

Chen, D. (2012). **Online Retail II** [Dataset]. UCI Machine Learning Repository.

https://doi.org/10.24432/C5CG6D

Dataset licensed under Creative Commons Attribution 4.0 International (CC BY 4.0).

This project uses a processed version of the original dataset and includes independently developed data-processing workflows, analytical logic, and visualisations.

---

## 👩‍💻 Author

**Anuja Patole**

Electronics and Computer Science Engineering Student

Interested in Data Science, Data Analytics, Python, SQL, and Business Intelligence.

* GitHub: https://github.com/anujadevelops
* Project Repository: https://github.com/anujadevelops/ecommerce-sales-analysis

---

**Built as a hands-on data analytics project to explore how raw retail data can be transformed into actionable business insights.**
