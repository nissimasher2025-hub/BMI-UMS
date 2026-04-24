# BMI University Management System (BMI-UMS)

**Version**: 1.0 Minimal MVP  
**License**: 100% Open Source

---

## 🎓 Overview

A comprehensive, modular University Management System built for BMI University. This full-stack application manages the complete student lifecycle from admissions to graduation, including finance, academics, library, and certificate generation.

## 🏗️ Architecture

```
┌─────────────────────────────────────────────────────────┐
│                      FRONTEND                           │
│              React 18 + Vite + Tailwind CSS             │
│     Student Portal • Admin Dashboard • Faculty View     │
└─────────────────────────────────────────────────────────┘
                           │
                    REST API (DRF)
                           │
┌─────────────────────────────────────────────────────────┐
│                       BACKEND                           │
│              Django 5.1 + DRF + PostgreSQL              │
│                                                         │
│  ┌─────────┐ ┌─────────┐ ┌─────────┐ ┌─────────┐         │
│  │  Core   │ │Admissions│ │ Students │ │ Finance │    │
│  │(Auth)   │ │(Apply)  │ │ (Portal) │ │(Billing)│    │
│  └─────────┘ └─────────┘ └─────────┘ └─────────┘       │
│  ┌─────────┐ ┌─────────┐ ┌─────────┐                  │
│  │Courses &│ │ Library │ │Transcripts│                │
│  │ Exams   │ │(Catalog) │ │(PDF Gen) │                 │
│  └─────────┘ └─────────┘ └─────────┘                   │
└─────────────────────────────────────────────────────────┘
                           │
                    PostgreSQL 16
```

## 🚀 Quick Start

### Prerequisites
- Docker & Docker Compose
- Node.js 18+ (for local frontend dev)
- Python 3.11+ (for local backend dev)

### Option 1: Docker (Recommended)
```bash
# Clone the repository
git clone <repository-url>
cd bmi-ums

# Start all services
docker-compose up --build

# Create superuser
docker-compose exec web python manage.py createsuperuser

# Access the application
# Frontend: http://localhost:5173
# Backend API: http://localhost:8000/api/
# Admin Panel: http://localhost:8000/admin/
```

### Option 2: Local Development

**Backend:**
```bash
cd backend
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
# Edit .env with your database credentials
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

**Frontend:**
```bash
cd frontend
npm install
cp .env.example .env
npm run dev
```

## 📁 Project Structure

```
bmi-ums/
├── backend/                      # Django Backend
│   ├── bmi_ums/                 # Project Configuration
│   │   ├── settings.py
│   │   ├── urls.py
│   │   ├── wsgi.py
│   │   └── asgi.py
│   ├── core/                    # Authentication & User Management
│   │   ├── models.py
│   │   ├── serializers.py
│   │   ├── views.py
│   │   └── urls.py
│   ├── admissions/              # Admissions Module
│   ├── students/                # Student Portal
│   ├── finance/                 # Fee Management
│   ├── courses_exams/           # Academic Management
│   ├── library/                 # Library Catalog
│   ├── transcripts/             # PDF Generation
│   ├── requirements.txt
│   ├── Dockerfile
│   └── manage.py
├── frontend/                     # React Frontend
│   ├── src/
│   │   ├── components/          # Reusable UI Components
│   │   ├── pages/               # Route Pages
│   │   ├── hooks/               # Custom React Hooks
│   │   ├── contexts/            # Auth & Global State
│   │   ├── services/            # API Integration
│   │   ├── utils/               # Helpers
│   │   ├── assets/              # Images, Fonts
│   │   ├── App.jsx
│   │   └── main.jsx
│   ├── public/
│   ├── index.html
│   ├── package.json
│   ├── vite.config.js
│   ├── tailwind.config.js
│   └── Dockerfile
├── nginx/                        # Reverse Proxy
│   └── nginx.conf
├── docker-compose.yml            # Full Stack Orchestration
├── scripts/                      # Utility Scripts
│   ├── setup.sh
│   └── seed_data.py
├── docs/                         # Documentation
│   ├── API.md
│   ├── DEPLOYMENT.md
│   └── DEVELOPMENT.md
└── README.md                     # This file
```

## 🛠️ Tech Stack

### Backend
- **Framework**: Django 5.1 + Django REST Framework
- **Database**: PostgreSQL 16
- **Authentication**: JWT (SimpleJWT) + Role-Based Access Control
- **PDF Generation**: WeasyPrint
- **Image Processing**: Pillow

### Frontend
- **Framework**: React 18
- **Build Tool**: Vite
- **Styling**: Tailwind CSS
- **Routing**: React Router DOM
- **HTTP Client**: Axios
- **State Management**: React Context API

### Infrastructure
- **Containerization**: Docker + Docker Compose
- **Web Server**: Nginx (reverse proxy)
- **Task Queue**: Celery + Redis (future expansion)

## 👥 User Roles

| Role | Capabilities |
|------|-------------|
| **Admin** | Full system access, user management, reports |
| **Student** | View courses, register for exams, pay fees, download transcripts |
| **Faculty** | Manage courses, grade students, view class lists |
| **Finance** | Manage fee structures, process payments, generate invoices |
| **Library** | Manage book catalog, process borrow requests |

## 📚 API Documentation

API documentation is available at `/api/docs/` when running in debug mode.

Key endpoints:
- `POST /api/auth/login/` - JWT token obtain
- `POST /api/auth/refresh/` - JWT token refresh
- `GET /api/admissions/applications/` - List admission applications
- `POST /api/admissions/apply/` - Submit new application
- `GET /api/students/profile/` - Student profile
- `GET /api/finance/fees/` - Fee details
- `GET /api/library/books/` - Library catalog

## 🧪 Testing

```bash
# Backend tests
docker-compose exec web python manage.py test

# Frontend tests
cd frontend && npm test
```

## 🚢 Deployment

See [docs/DEPLOYMENT.md](docs/DEPLOYMENT.md) for production deployment guides.

## 📈 Roadmap

### Phase 1: MVP (Current) ✅
- [x] Core authentication & RBAC
- [x] Admissions workflow
- [x] Student portal basics
- [x] Fee management
- [x] Course & exam registration
- [x] PDF transcript generation
- [x] Library catalog

### Phase 2: Expansion (Planned)
- [ ] Attendance tracking
- [ ] Grading system
- [ ] Payment gateway integration
- [ ] Email notifications (Celery)
- [ ] Mobile-responsive design
- [ ] Analytics dashboard

### Phase 3: Scale
- [ ] Kubernetes deployment
- [ ] Microservices migration
- [ ] SSO integration (Keycloak)
- [ ] Multi-campus support

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch: `git checkout -b feature/your-feature`
3. Commit changes: `git commit -m 'Add your feature'`
4. Push to branch: `git push origin feature/your-feature`
5. Submit a pull request

## 📄 License

This project is open source and available under the MIT License.

## 🆘 Support

For support, email support@bmi-university.edu or open an issue on GitHub.

---

**Built with ❤️ for BMI University**
