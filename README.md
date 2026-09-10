# 💰 Expense Tracker

A full-featured personal expense management web application built with
**Python, Streamlit, and Supabase**.

What started as a simple command-line expense tracker has evolved into a
complete cloud-connected web application with authentication, cloud
storage, interactive analytics, reports, multi-currency support,
transaction management, and a polished responsive interface.

------------------------------------------------------------------------

## 🚀 Version 3.0

**v3.0** transforms the original command-line expense tracker into a
complete cloud-connected web application.

### From

> Python CLI + MySQL + basic reports

### To

> 🌐 Web Application + Supabase + Authentication + Analytics + Reports +
> Multi-Currency + Cloud Data

------------------------------------------------------------------------

## ✨ Features

### 🔐 Authentication & Accounts

-   User registration and login
-   Supabase Authentication
-   Secure password authentication
-   Persistent login sessions
-   Session restoration after browser refresh
-   Secure logout
-   User-specific expense data
-   Automatic user profile creation
-   Account settings
-   Password change functionality

### 🏠 Dashboard

A centralized overview of your financial activity.

-   Total spending
-   Average expense
-   Transaction count
-   Largest expense
-   Recent transactions
-   Monthly spending trends
-   Category-wise spending
-   Interactive charts
-   Spending insights
-   Quick Add Expense functionality

### 💸 Expense Management

Manage expenses directly from the web interface.

-   Add expenses
-   Edit existing expenses
-   Delete individual expenses
-   Bulk delete multiple expenses
-   Expense confirmation dialogs
-   Date selection
-   Category selection
-   Description support
-   Amount validation
-   User-specific expense storage

### 🧾 Transactions

A dedicated transaction management interface.

-   Complete transaction history
-   Search transactions
-   Search by description
-   Search by category
-   Category filtering
-   Date range filtering
-   Minimum amount filtering
-   Maximum amount filtering
-   Sort by:
    -   Newest first
    -   Oldest first
    -   Highest amount
    -   Lowest amount
    -   Highest ID
    -   Lowest ID
    -   Category A → Z
    -   Category Z → A
-   Individual edit/delete actions
-   Multi-select transactions
-   Bulk deletion
-   Clear filters
-   Currency-aware filtering

### 📊 Analytics

Interactive spending analytics powered by Pandas and Plotly.

-   Spending overview
-   Category analysis
-   Spending trends
-   Daily spending
-   Monthly spending
-   Category-wise spending distribution
-   Highest spending categories
-   Average spending
-   Period comparisons
-   Weekend vs weekday spending
-   Unusual spending detection
-   Small-expense analysis
-   Daily spending rate
-   Current-month spending
-   Projected monthly spending
-   Custom analysis periods
-   Interactive Plotly charts

### 📈 Reports

Generate structured reports for selected periods.

Supported periods include:

-   This Month
-   Last Month
-   Last 3 Months
-   Custom Date Range

Reports include:

-   Total spending
-   Average expense
-   Largest expense
-   Daily average
-   Spending trends
-   Category breakdown
-   Transaction details
-   Key takeaways
-   Spending insights

Reports can also be exported.

### 📤 Export

Export your expense data for external use.

Supported formats:

-   CSV
-   Excel (`.xlsx`)

Exports include converted currency values based on your selected
currency.

### 📥 Import

Import existing expenses from CSV files.

-   CSV upload
-   Column normalization
-   Data validation
-   Preview imported data
-   Accepted/rejected transaction handling
-   Rejected transaction export
-   Bulk import into your account

### 🏷️ Custom Categories

Manage your own expense categories.

-   Add categories
-   Delete categories
-   User-specific categories
-   Categories available throughout the application

### 💱 Multi-Currency Support

The application supports:

-   🇮🇳 INR --- Indian Rupee
-   🇺🇸 USD --- US Dollar
-   🇪🇺 EUR --- Euro
-   🇬🇧 GBP --- British Pound

Features include:

-   Currency preference in settings
-   Live exchange rates
-   Automatic conversion
-   Currency-aware expense entry
-   Currency-aware analytics
-   Currency-aware reports
-   Currency-aware transaction filtering
-   Currency-aware exports

### Important

Expenses are stored internally using **INR as the base currency**.

Changing your preferred currency only changes how values are displayed.
It does **not** modify your original transaction data.

Exchange rates are retrieved through the Frankfurter API and cached to
reduce unnecessary requests.

### ⚙️ Settings

Personalize your account and application.

-   Currency preference
-   Date format preference
-   Account information
-   Password management
-   Session management
-   Logout

### 📱 Responsive Interface

The application is designed to work across:

-   Desktop
-   Laptop
-   Tablet
-   Mobile

The interface includes:

-   Responsive layouts
-   Dark-themed UI
-   Custom styling
-   Modern cards
-   Interactive dialogs
-   Responsive navigation
-   Mobile-friendly transaction management

------------------------------------------------------------------------

## 🛠️ Tech Stack

### Frontend / UI

-   **Streamlit**
-   Custom HTML/CSS
-   Plotly
-   Responsive layouts

### Backend

-   **Python**
-   Service-based application architecture

### Database

-   **PostgreSQL**
-   **Supabase**

### Authentication

-   **Supabase Auth**
-   Persistent browser sessions
-   Cookie-based session restoration

### Data Processing

-   **Pandas**
-   OpenPyXL

### APIs

-   Frankfurter Exchange Rate API

### Security

-   Supabase authentication
-   Environment/Streamlit secrets
-   User-specific database queries
-   Password validation
-   Secure session handling

------------------------------------------------------------------------

## 🏗️ Project Structure

``` text
Expense_Tracker_With_Insights/
│
├── app.py
├── auth.py
├── config.py
├── database.py
│
├── pages/
│   ├── dashboard.py
│   ├── expense_manager.py
│   ├── transactions.py
│   ├── analytics.py
│   ├── reports.py
│   └── settings.py
│
├── services/
│   ├── dashboard_service.py
│   ├── expense_service.py
│   └── supabase_auth.py
│
├── ui/
│   ├── theme.py
│   └── components/
│
├── utils/
│   ├── charts.py
│   ├── currency.py
│   ├── helper.py
│   └── validators.py
│
├── assets/
│
├── config_example.py
├── requirements.txt
├── LICENSE
├── README.md
└── .gitignore
```

------------------------------------------------------------------------

## 🔄 Application Architecture

``` text
                    ┌───────────────────┐
                    │    Streamlit UI   │
                    └─────────┬─────────┘
                              │
             ┌────────────────┼────────────────┐
             │                │                │
             ▼                ▼                ▼
        Dashboard       Transactions      Analytics
             │                │                │
             └────────────────┼────────────────┘
                              │
                              ▼
                    ┌───────────────────┐
                    │ Service Layer     │
                    ├───────────────────┤
                    │ Expense Service   │
                    │ Dashboard Service │
                    │ Supabase Auth     │
                    └─────────┬─────────┘
                              │
                 ┌────────────┴────────────┐
                 ▼                         ▼
          Supabase Auth              PostgreSQL
          Authentication               Database
```

------------------------------------------------------------------------

## 🗃️ Data Architecture

Expenses use **INR as the internal base currency**.

``` text
User enters expense
        │
        ▼
Selected Currency
        │
        ▼
Convert → INR
        │
        ▼
PostgreSQL / Supabase
        │
        ▼
Stored Expense
        │
        ├───────────────┐
        ▼               ▼
   Dashboard       Transactions
        │               │
        └───────┬───────┘
                ▼
        Convert INR →
        User Currency
```

This keeps historical expense values consistent even when the user
changes their preferred display currency.

------------------------------------------------------------------------

## 📦 Installation

### 1. Clone the repository

``` bash
git clone https://github.com/AshirNarang/Expense_Tracker_With_Insights.git

cd Expense_Tracker_With_Insights
```

### 2. Create a virtual environment

#### Windows

``` bash
python -m venv .venv

.venv\Scripts\activate
```

#### macOS / Linux

``` bash
python3 -m venv .venv

source .venv/bin/activate
```

### 3. Install dependencies

``` bash
pip install -r requirements.txt
```

------------------------------------------------------------------------

## 🔑 Configuration

The application requires Supabase credentials.

Create:

``` text
.streamlit/secrets.toml
```

with your own credentials:

``` toml
SUPABASE_URL = "your_supabase_url"
SUPABASE_KEY = "your_supabase_key"
```

### ⚠️ Security

Never commit:

``` text
.streamlit/secrets.toml
.env
```

to GitHub.

Keep all private credentials in your local/deployment secrets
configuration.

------------------------------------------------------------------------

## 🗄️ Supabase Setup

The application uses Supabase for:

-   Authentication
-   PostgreSQL database
-   User profiles
-   Expenses
-   Categories
-   User preferences

Create your Supabase project and configure the required database tables
before running the application.

------------------------------------------------------------------------

## ▶️ Run Locally

Start the Streamlit application:

``` bash
streamlit run app.py
```

The application will be available at:

``` text
http://localhost:8501
```

------------------------------------------------------------------------

## ☁️ Deployment

The application is designed to be deployed as a Streamlit web
application.

Deployment architecture:

``` text
GitHub
   │
   ▼
Streamlit Deployment
   │
   ├── Application Code
   ├── Secrets
   └── Dependencies
   │
   ▼
Supabase
   │
   ├── Authentication
   └── PostgreSQL Database
```

For production deployment, configure your Supabase credentials through
the deployment platform's secret management system rather than
committing them to the repository.

------------------------------------------------------------------------

## 📊 Version History

### v1.0 --- CLI Expense Tracker

The original project started as a command-line application.

Features included:

-   Add expenses
-   View expenses
-   Search expenses
-   Update expenses
-   Delete expenses
-   CSV import/export
-   MySQL storage
-   Basic reports

### v2.0 --- Data & Insights

The project was expanded with data processing and analytical
capabilities.

Added:

-   Pandas integration
-   Spending summaries
-   Category analysis
-   Monthly analysis
-   Top expenses
-   Statistical insights
-   Improved reporting

### v3.0 --- Full Web Application 🚀

The project was completely transformed into a cloud-connected web
application.

Major additions:

-   🌐 Complete web interface
-   🔐 Supabase authentication
-   ☁️ Supabase PostgreSQL database
-   👤 Multi-user support
-   🏠 Dashboard
-   🧾 Transaction management
-   📊 Interactive analytics
-   📈 Advanced reports
-   💱 Multi-currency support
-   🔎 Advanced search and filtering
-   🗑️ Bulk deletion
-   🏷️ Custom categories
-   📥 CSV import
-   📤 CSV export
-   📊 Excel export
-   ⚙️ User preferences
-   🔑 Password management
-   🔄 Persistent authentication sessions
-   📱 Responsive interface
-   🎨 Complete UI redesign

------------------------------------------------------------------------

## 🔮 Future Roadmap

Potential future improvements:

-   [ ] AI-powered spending insights
-   [ ] Natural-language expense entry
-   [ ] Voice-based expense entry
-   [ ] Automatic expense categorization
-   [ ] Spending predictions
-   [ ] Anomaly detection
-   [ ] Budget tracking
-   [ ] Budget alerts
-   [ ] Recurring expenses
-   [ ] Financial goals
-   [ ] More currencies
-   [ ] Advanced financial recommendations
-   [ ] PWA / installable mobile experience

------------------------------------------------------------------------

## 🧪 Current Status

**Version:** `3.0.0`

**Status:** Deployment-ready

The application has been tested across desktop and mobile layouts and
includes cloud authentication, persistent user data, transaction
management, analytics, reports, and multi-currency functionality.

------------------------------------------------------------------------

## 📸 Screenshots

### Dashboard

![Dashboard](screenshots/dashboard.png)

### Expense Management

![Expense Management](screenshots/manage.png)

### Transactions

![Transactions](screenshots/transactions.png)

### Analytics

![Analytics](screenshots/analytics.png)

### Smart Insights

![Smart Insights](screenshots/insights.png)

### Reports

![Reports](screenshots/reports.png)

### Profile & Preferences

![Profile](screenshots/profile.png)

------------------------------------------------------------------------

## 👨‍💻 Author

**Ashir Narang**

Built as a personal full-stack development project while learning and
working with Python, Streamlit, databases, APIs, authentication, data
analysis, and web application development.

------------------------------------------------------------------------

## 📄 License

This project is licensed under the MIT License.

See [LICENSE](LICENSE) for details.
