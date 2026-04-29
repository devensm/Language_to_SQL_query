# 🛒 QueryMind - Natural Language to SQL BI Dashboard

An intelligent e-commerce business intelligence dashboard that converts plain English questions into SQL queries and instant visualizations. Built with Streamlit and powered by Google Gemini AI.

![Python](https://img.shields.io/badge/Python-3.8+-blue.svg)
![Streamlit](https://img.shields.io/badge/Streamlit-1.35.0+-red.svg)
![Gemini](https://img.shields.io/badge/Google%20Gemini-2.5%20Flash-orange.svg)
![License](https://img.shields.io/badge/License-MIT-green.svg)

## ✨ Features

- **🧠 AI-Powered NL2SQL**: Converts natural language questions into accurate SQLite queries using Google Gemini 2.5 Flash Lite
- **📊 Auto Visualizations**: Instantly generates interactive Plotly bar charts for every query result
- **📈 Descriptive Statistics**: Automatic mean, max, min, and std summary for numeric results
- **🚨 Outlier Detection**: IQR-based outlier analysis highlights anomalies in your data
- **💡 Sample Query Shortcuts**: One-click sample questions to get started instantly
- **🕑 Query History**: Tracks all your previous queries and results in the session
- **🎨 Tabbed Results UI**: Clean Results / Chart / Statistics / Outliers tabs for every query
- **📱 Responsive Design**: Works seamlessly on desktop and mobile devices

## 🚀 Demo

The application features:
- A clean hero section with query input and sample query buttons
- AI-generated SQL displayed with syntax highlighting
- Results in an interactive dataframe with full sorting and filtering
- Auto-generated bar charts aggregated and sorted for clarity
- Sidebar schema reference for all three database tables

## 🛠️ Technology Stack

- **Frontend**: Streamlit with tabbed UI and custom layout
- **AI Backend**: Google Gemini 2.5 Flash Lite (NL2SQL generation)
- **Database**: SQLite (auto-created on first launch)
- **Data Processing**: Pandas, Requests
- **Visualization**: Plotly Express
- **Fonts**: Default Streamlit design system

## 📋 Prerequisites

Before running this application, make sure you have:

- Python 3.8 or higher installed
- pip (Python package manager)
- A Google Gemini API key (free at [aistudio.google.com](https://aistudio.google.com/app/apikey))
- Internet connection (for downloading the dataset on first launch)

## 🔧 Installation

1. **Clone the repository**
   ```bash
   git clone https://github.com/your-username/querymind-nl2sql
   cd querymind-nl2sql
   ```

2. **Create a virtual environment** (recommended)
   ```bash
   python -m venv venv

   # On Windows
   venv\Scripts\activate

   # On macOS/Linux
   source venv/bin/activate
   ```

3. **Install required packages**
   ```bash
   pip install -r requirements.txt
   ```

## 🎮 Usage

1. **Run the Streamlit application**
   ```bash
   streamlit run app.py
   ```

2. **Open your browser**
   - The application will automatically open in your default browser
   - If not, navigate to `http://localhost:8501`

3. **Enter your API key**
   - Paste your Google Gemini API key in the **sidebar** (top of the left panel)
   - Get a free key at [aistudio.google.com/app/apikey](https://aistudio.google.com/app/apikey)

4. **Ask a question**
   - Type a plain English question or click a sample query button
   - Hit **🔍 Run Query** to get instant SQL + results + chart

## 📊 How It Works

### Natural Language to SQL Pipeline

1. **Data Setup**: On first launch, the app downloads three CSV datasets from Mockaroo (customers, products, orders) and loads them into a local SQLite database automatically

2. **Query Understanding**:
   - The user's question is sent to Gemini 2.5 Flash Lite along with the full database schema
   - Gemini classifies the intent as `success`, `clarification_needed`, or `error`

3. **SQL Generation**:
   - Gemini returns a valid SQLite SELECT query strictly based on the schema
   - No INSERT / UPDATE / DELETE / DROP queries are ever generated

4. **Execution & Display**:
   - The query runs against the local SQLite database
   - Results are displayed in a tabbed UI with a dataframe, chart, stats, and outlier report

5. **Visualization**:
   - Results are aggregated by the first column and sorted descending
   - Top 20 rows are plotted as a Plotly bar chart

6. **Outlier Detection**:
   - IQR method (Q1 − 1.5×IQR, Q3 + 1.5×IQR) flags anomalies in all numeric columns

## 📁 Project Structure

```
querymind-nl2sql/
│
├── app.py              # Main Streamlit application
├── requirements.txt    # Python dependencies
└── README.md           # Project documentation
```

> **Note**: `ecommerce.db` is auto-generated at runtime — no manual database setup needed.

## 🗄️ Database Schema

The app uses a three-table SQLite e-commerce database:

| Table | Key Columns |
|---|---|
| **customers** | customer_id, first_name, last_name, city, country, loyalty_points |
| **products** | product_id, product_name, price, category, brand, rating, stock_quantity |
| **orders** | order_id, customer_id, product_id, quantity, total_price, order_date, status |

## 💬 Example Questions

| Natural Language | What it queries |
|---|---|
| Show top 5 customers by total spending | JOIN + GROUP BY + SUM + ORDER BY |
| Average price of products per category | GROUP BY + AVG |
| Which country has the least total sales? | JOIN + SUM + ORDER BY ASC |
| Product with highest sales last month | Date filter + ORDER BY |
| Average number of orders per day per country | GROUP BY + date functions |

## 📦 Dependencies

```
streamlit>=1.35.0      # Web application framework
google-genai>=1.0.0    # Google Gemini AI client
pandas>=2.0.0          # Data manipulation
plotly>=5.0.0          # Interactive visualizations
requests>=2.31.0       # HTTP requests for dataset download
```

## 🔮 Future Enhancements

- [ ] Upload your own CSV and auto-generate schema
- [ ] Support for PostgreSQL / MySQL connections
- [ ] Export results as CSV or PDF
- [ ] Collaborative filtering for query suggestions
- [ ] TMDB API integration for richer product metadata
- [ ] Multi-turn conversational query refinement
- [ ] Deploy to Streamlit Cloud with persistent database

## 🤝 Contributing

Contributions are welcome! Here's how you can help:

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/AmazingFeature`)
3. Commit your changes (`git commit -m 'Add some AmazingFeature'`)
4. Push to the branch (`git push origin feature/AmazingFeature`)
5. Open a Pull Request

## 📝 License

This project is open source and available under the [MIT License](LICENSE).

## 👨‍💻 Author

**Your Name**
- GitHub: [@your-username](https://github.com/your-username)

## 🙏 Acknowledgments

- E-commerce dataset from [Mockaroo](https://mockaroo.com)
- [Google Gemini](https://aistudio.google.com) for the AI backbone
- [Streamlit](https://streamlit.io) for the amazing web framework
- [Plotly](https://plotly.com) for interactive charts

## 📧 Contact

For questions, suggestions, or feedback, please open an issue on GitHub.

---

<div align="center">
  <strong>⭐ If you like this project, please give it a star! ⭐</strong>
</div>
