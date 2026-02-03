# Chemical Equipment Parameter Visualizer (CEPV)

A comprehensive **Hybrid Web + Desktop Application** for visualizing and analyzing chemical equipment parameters. Upload CSV files, perform statistical analysis, and generate insightful visualizations and PDF reports.

##  Overview

This project demonstrates a full-stack application with:
- **Django REST API Backend**
- **React.js Web Frontend** 
- **PyQt5 Desktop Application**
- CSV data processing with Pandas
- Interactive visualizations
- PDF report generation

##  Key Features

 **CSV Upload** - Upload equipment data via web or desktop  
 **Data Analysis** - Automatic calculation of statistics and summaries  
 **Interactive Charts** - Bar, Line, and Pie charts  
 **PDF Reports** - Download comprehensive analysis reports  
 **History Management** - Stores last 5 uploaded datasets  
 **Authentication** - User registration and token-based auth  
 **Dual Frontend** - Web browser + Native desktop app  

##  Tech Stack

| Layer | Technology |
|-------|-----------|
| Backend | Django 4.2 + Django REST Framework |
| Web Frontend | React 18 + Chart.js |
| Desktop Frontend | PyQt5 + Matplotlib |
| Data Processing | Pandas |
| Database | SQLite |
| PDF Generation | ReportLab |

##  Project Structure

```
CEPV/
├── backend/                    # Django REST API
│   ├── chemical_equipment/     # Project settings
│   ├── equipment/              # Main app
│   ├── manage.py
│   └── requirements.txt
├── web-frontend/               # React App
│   ├── src/
│   │   ├── components/
│   │   ├── services/
│   │   └── App.js
│   └── package.json
├── desktop-app/                # PyQt5 App
│   ├── main.py
│   └── requirements.txt
├── sample_equipment_data.csv
└── README.md
```

##  Quick Start

### Prerequisites

- Python 3.8+
- Node.js 14+
- pip and npm

### 1. Backend Setup

```bash
cd backend

# Install dependencies
pip install -r requirements.txt

# Run migrations
python manage.py migrate

# Create admin user
python manage.py createsuperuser --username admin --email admin@example.com
python set_password.py  # Sets password to 'admin123'

# Start server
python manage.py runserver 0.0.0.0:8000
```

Backend API: `http://localhost:8000/api/`

### 2. Web Frontend Setup

```bash
cd web-frontend

# Install dependencies
npm install

# Start development server
npm start
```

Web app: `http://localhost:3000/`

### 3. Desktop App Setup

```bash
cd desktop-app

# Install dependencies
pip install -r requirements.txt

# Run application
python main.py
```

##  Usage

### Web Application

1. Open `http://localhost:3000`
2. Login with `admin` / `admin123` (optional)
3. Click "Upload" → Select CSV file → Upload
4. View dashboard with statistics and charts
5. Download PDF reports

### Desktop Application

1. Run `python main.py`
2. Login (optional)
3. Click "Upload CSV" → Select file
4. View data table and visualizations
5. Generate PDF reports

### CSV Format

Required columns:
```csv
Equipment Name,Type,Flowrate,Pressure,Temperature
Pump-1,Pump,120,5.2,110
Compressor-1,Compressor,95,8.4,95
```

- Use `sample_equipment_data.csv` for testing
- Max file size: 5MB
- Only last 5 datasets are stored

##  API Endpoints

### Authentication
- `POST /api/auth/register/` - Register user
- `POST /api/auth/login/` - Login
- `POST /api/auth/logout/` - Logout

### Datasets
- `GET /api/datasets/` - List all datasets
- `POST /api/datasets/upload/` - Upload CSV
- `GET /api/datasets/{id}/` - Get dataset details
- `GET /api/datasets/{id}/summary/` - Get statistics
- `GET /api/datasets/{id}/chart_data/` - Get chart data
- `GET /api/datasets/{id}/download_pdf/` - Download PDF
- `GET /api/datasets/history/` - Last 5 datasets

### Equipment
- `GET /api/equipment/` - List all equipment
- `GET /api/equipment/?dataset={id}` - Filter by dataset

##  Features in Detail

### Data Processing
- **CSV Parsing**: Pandas-based parsing with validation
- **Statistics**: Auto-calculation of averages and distributions
- **Database**: SQLite storage for persistence

### Visualizations
- **Web**: Chart.js interactive charts (Bar, Line, Pie)
- **Desktop**: Matplotlib high-quality charts
- **Responsive**: Adapts to different screen sizes

### PDF Reports
- Professional formatting with ReportLab
- Includes:
  - Dataset metadata
  - Summary statistics
  - Equipment type distribution
  - Detailed equipment list

### History Management
- Maintains last 5 datasets automatically
- Auto-deletion of older datasets
- Quick access to recent uploads

##  Troubleshooting

**Backend port in use:**
```bash
python manage.py runserver 8001
```

**Frontend port in use:**
```bash
PORT=3001 npm start
```

**CORS errors:**
- Ensure backend `CORS_ALLOW_ALL_ORIGINS = True`
- Check backend is running on port 8000

**PyQt5 installation fails:**
```bash
pip install PyQt5 --user
```

##  Development

### Running Tests

Backend:
```bash
cd backend
python manage.py test
```

Frontend:
```bash
cd web-frontend
npm test
```
