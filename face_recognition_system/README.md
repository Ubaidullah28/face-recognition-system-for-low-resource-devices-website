# Face Recognition System for low resource devices

A Django-based web application for real-time face recognition, person registration, and attendance tracking using advanced deep learning models.

## Features

- **Real-time Face Detection & Recognition**: Uses InsightFace for accurate face detection and embedding generation
- **Gender Classification**: Predicts gender using MobileNetV3 ONNX model
- **Person Registration**: Register new persons with face embeddings
- **Attendance Tracking**: Automatic attendance logging with timestamps
- **Live Tracking**: Real-time video feed with face recognition
- **Admin Dashboard**: Manage users, view attendance records, and monitor unknown faces
- **Unknown Faces Detection**: Tracks and stores unrecognized faces for security

## Tech Stack

- **Backend**: Django 6.0.3 (Python Web Framework)
- **Database**: PostgreSQL
- **Face Recognition**: InsightFace (buffalo_l model)
- **Gender Detection**: ONNX Runtime with MobileNetV3
- **Image Processing**: OpenCV (cv2)
- **Web Server**: Django Development Server (for development)

## Prerequisites

- Python 3.8 or higher
- PostgreSQL 12 or higher
- pip (Python package manager)
- Virtual environment (recommended)

## Installation

### 1. Clone/Download the Project

```bash
cd face_recognition_system
```

### 2. Create and Activate Virtual Environment

**On Windows (PowerShell):**
```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
```

**On Windows (Command Prompt):**
```cmd
python -m venv venv
venv\Scripts\activate.bat
```

**On macOS/Linux:**
```bash
python3 -m venv venv
source venv/bin/activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure Database

Before running migrations, ensure PostgreSQL is running and create the database:

```sql
-- Connect to PostgreSQL as superuser
CREATE DATABASE face_system;
CREATE USER face_user WITH PASSWORD 'StrongPassword123';
ALTER ROLE face_user SET client_encoding TO 'utf8';
ALTER ROLE face_user SET default_transaction_isolation TO 'read committed';
ALTER ROLE face_user SET default_transaction_deferrable TO on;
ALTER ROLE face_user SET timezone TO 'UTC';
GRANT ALL PRIVILEGES ON DATABASE face_system TO face_user;
```

**Note**: Update the database credentials in `face_recognition_system/settings.py` if you use different values.

### 5. Run Database Migrations

```bash
python manage.py migrate
```

### 6. Create Superuser (Admin Account)

```bash
python manage.py createsuperuser
```

Follow the prompts to create an admin account.

### 7. Download Face Recognition Model

The system uses InsightFace's buffalo_l model. It will be automatically downloaded on first use, or you can pre-download it:

```bash
python manage.py shell
>>> from recognition.face_engine import FaceEngine
>>> engine = FaceEngine()
>>> exit()
```

## Running the Application

### Development Server

```bash
python manage.py runserver
```

The application will be available at `http://localhost:8000`

### Access Points

- **Login Page**: `http://localhost:8000/login/`
- **Admin Dashboard**: `http://localhost:8000/admin/`
- **Live Tracking**: `http://localhost:8000/live/` (requires login)
- **Register Person**: `http://localhost:8000/register/` (requires login)
- **Attendance Records**: `http://localhost:8000/attendance/` (requires login)
- **Unknown Faces**: `http://localhost:8000/unknown/` (requires login)

## Project Structure

```
face_recognition_system/
├── core/                          # Core application (Person model, Attendance)
│   ├── models.py                 # Person, Attendance models
│   ├── views.py                  # Core views
│   ├── admin.py                  # Django admin configuration
│   └── migrations/               # Database migrations
├── recognition/                   # Recognition application
│   ├── face_engine.py            # Face detection & embedding engine
│   ├── gender_engine.py          # Gender classification engine
│   ├── camera.py                 # Camera and frame processing
│   ├── views.py                  # Recognition views
│   ├── models.py                 # Recognition models
│   └── urls.py                   # URL routes
├── face_recognition_system/       # Main Django project
│   ├── settings.py               # Django settings
│   ├── urls.py                   # Root URL configuration
│   ├── wsgi.py                   # WSGI configuration
│   └── asgi.py                   # ASGI configuration
├── templates/                     # HTML templates
│   ├── base.html                 # Base template
│   ├── login.html                # Login page
│   ├── dashboard.html            # Admin dashboard
│   ├── live_tracking_simple.html # Live tracking page
│   ├── register_person.html      # Person registration
│   ├── attendance.html           # Attendance records
│   └── unknown_faces.html        # Unknown faces view
├── static/                        # Static files (CSS, JS)
│   ├── css/
│   │   └── style.css
│   └── js/
│       └── capture.js
├── media/                         # User-uploaded media
│   ├── persons/                  # Registered person images
│   └── unknown/                  # Unknown faces
├── models/                        # Pre-trained ML models
│   └── gender_mobilenetv3.onnx   # Gender prediction model
├── manage.py                      # Django management script
└── requirements.txt               # Python dependencies
```

## Configuration

### Database Settings
Edit `face_recognition_system/settings.py`:
```python
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.postgresql',
        'NAME': 'face_system',
        'USER': 'face_user',
        'PASSWORD': 'StrongPassword123',
        'HOST': 'localhost',
        'PORT': '5432',
    }
}
```

### Camera Device
In `recognition/views.py`, modify the camera index:
```python
cam = Camera(0)  # 0 for default camera, change if using different device
```

## API Endpoints

### Authentication
- `POST /login/` - User login
- `POST /logout/` - User logout

### Face Recognition
- `GET /live/` - Live face recognition feed
- `POST /video_feed/` - Video stream endpoint
- `POST /capture_face/` - Capture and process face

### Person Management
- `GET /register/` - Person registration page
- `POST /save_person/` - Save registered person

### Attendance
- `GET /attendance/` - View attendance records
- `GET /attendance_data/` - Get attendance data (JSON)

### Unknown Faces
- `GET /unknown/` - View unknown faces
- `GET /delete_unknown/<id>/` - Delete unknown face

## Troubleshooting

### PostgreSQL Connection Issues
```
Error: could not connect to server: Connection refused
```
**Solution**: Ensure PostgreSQL service is running:
- **Windows**: `psql` command in PowerShell, or check Services
- **macOS/Linux**: `brew services start postgresql`

### Camera Not Detected
```
Error: Cannot open camera
```
**Solutions**:
- Check if camera device is available and not in use
- Try different camera index (0, 1, 2, etc.)
- Ensure camera permissions are granted

### Model Download Issues
If InsightFace models fail to download, manually download from:
- [InsightFace Model Zoo](https://github.com/deepinsight/insightface/tree/master/model_zoo)
- Place models in the appropriate directory

### Memory Issues with Large Datasets
The face recognition engine loads models into memory. For production:
- Consider implementing model optimization
- Use batch processing for multiple faces
- Implement caching strategies

## Development Notes

### Creating a New Django App
```bash
python manage.py startapp myapp
```

### Collecting Static Files (Production)
```bash
python manage.py collectstatic
```

### Backup Database
```bash
pg_dump -U face_user face_system > backup.sql
```

### Restore Database
```bash
psql -U face_user face_system < backup.sql
```

## Performance Optimization

1. **Database Indexing**: Add indexes on frequently queried fields
2. **Caching**: Implement Redis for caching embeddings
3. **Batch Processing**: Process multiple frames in batches
4. **Model Quantization**: Use quantized versions of InsightFace models
5. **Load Balancing**: Use Nginx/Apache for production deployment

## Security Recommendations

1. **Change SECRET_KEY** in `settings.py` for production
2. **Set DEBUG = False** in production
3. **Use environment variables** for sensitive data (database credentials)
4. **Enable HTTPS** in production
5. **Set ALLOWED_HOSTS** to your domain
6. **Use strong database passwords**
7. **Implement rate limiting** for API endpoints
8. **Regular security updates** for all dependencies

## Production Deployment

For production deployment, consider:
- Using Gunicorn/uWSGI as application server
- Using Nginx as reverse proxy
- Setting up SSL/TLS certificates
- Using environment-based configuration
- Implementing proper logging and monitoring
- Database backups and replication
- Cache backend (Redis)

## License

[Specify your license here]

## Support & Contribution

For issues, questions, or contributions, please contact the development team.

## Authors

- **Your Name/Team** - Development and Integration
- **InsightFace Team** - Face recognition models
- **Django Community** - Web framework

---

**Last Updated**: June 2026
