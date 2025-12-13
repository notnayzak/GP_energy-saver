# AI Saver Energy - Backend

Django backend for the AI Saver Energy project with Firebase integration.

## Project Structure

```
ai-saver-energy-backend/
├── ai_saver_energy/          # Main Django project
│   ├── __init__.py
│   ├── settings.py           # Project settings
│   ├── urls.py              # Main URL configuration
│   ├── wsgi.py              # WSGI configuration
│   └── asgi.py              # ASGI configuration
├── core/                     # Core application
│   ├── management/
│   │   └── commands/
│   │       ├── generate_synthetic_data.py
│   │       └── listen_device_commands.py
│   ├── __init__.py
│   ├── apps.py
│   ├── admin.py
│   ├── models.py
│   ├── views.py             # API views
│   ├── urls.py              # API URL configuration
│   ├── firebase_config.py   # Firebase initialization
│   ├── ai_logic.py          # AI recommendation logic
│   └── tests.py
├── config/                   # Configuration files (gitignored)
│   └── serviceAccountKey.json
├── manage.py
├── requirements.txt
├── .env.example
├── .gitignore
└── README.md
```

## Setup Instructions

### 1. Prerequisites

- Python 3.8 or higher
- pip
- Firebase project with Firestore enabled

### 2. Installation

```bash
# Clone the repository
git clone <repository-url>
cd ai-saver-energy-backend

# Create virtual environment
python -m venv venv

# Activate virtual environment
# On Windows:
venv\Scripts\activate
# On macOS/Linux:
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt
```

### 3. Firebase Configuration

1. Go to your Firebase Console
2. Navigate to Project Settings → Service Accounts
3. Click "Generate New Private Key"
4. Save the JSON file as `serviceAccountKey.json`
5. Create a `config/` directory in the project root
6. Move `serviceAccountKey.json` to `config/serviceAccountKey.json`

### 4. Environment Configuration

```bash
# Copy the example environment file
cp .env.example .env

# Edit .env with your settings
# Update FIREBASE_CRED_PATH if needed
```

### 5. Database Setup

```bash
# Run migrations
python manage.py migrate

# Create superuser (optional)
python manage.py createsuperuser
```

### 6. Run the Development Server

```bash
python manage.py runserver
```

The API will be available at `http://localhost:8000/api/`

## Running Background Services

### Generate Synthetic Data

To continuously generate synthetic energy consumption data:

```bash
python manage.py generate_synthetic_data
```

Options:
- `--interval 10`: Set generation interval in seconds (default: 10)
- `--once`: Generate data once and exit

### Listen for Device Commands

To listen for device control commands from Firebase:

```bash
python manage.py listen_device_commands
```

This will continuously monitor the `device_commands` collection and update device states.

## API Endpoints

### Health Check
- **GET** `/api/health/`
- Returns server status

### Device Control
- **POST** `/api/device-control/`
- Body: 
  ```json
  {
    "appliance_id": "AC_001",
    "command": "on",
    "source": "UnityApp",
    "temperature": 24,
    "fan_speed": "medium"
  }
  ```

### Device States
- **GET** `/api/device-states/`
- Get all device states
- **GET** `/api/device-states/<device_id>/`
- Get specific device state

### Energy Readings
- **GET** `/api/energy-readings/`
- Query parameters:
  - `appliance_id`: Filter by appliance
  - `limit`: Number of records (default: 100)
  - `hours`: Get readings from last N hours

### AI Recommendations
- **GET** `/api/ai-recommendations/`
- Returns AI-generated energy saving recommendations

## Firebase Collections

### energy_readings
Stores energy consumption data:
```json
{
  "timestamp": "2024-12-07T10:30:00Z",
  "appliance_id": "AC_001",
  "power_watts": 1500,
  "status": "on",
  "room": "LivingRoom",
  "type": "air_conditioner"
}
```

### device_states
Stores current device states:
```json
{
  "status": "on",
  "temperature": 24,
  "fan_speed": "medium",
  "last_updated": "2024-12-07T10:30:00Z",
  "room": "LivingRoom",
  "type": "air_conditioner"
}
```

### device_commands
Receives control commands:
```json
{
  "timestamp": "2024-12-07T10:30:00Z",
  "appliance_id": "AC_001",
  "command": "on",
  "source": "UnityApp"
}
```

### ai_recommendations
Stores AI recommendations:
```json
{
  "timestamp": "2024-12-07T10:30:00Z",
  "appliance_id": "AC_001",
  "text": "AC running too long. Consider turning off.",
  "action_suggestion": "TurnOff",
  "priority": "high"
}
```

## Testing

```bash
# Run all tests
python manage.py test

# Run specific test
python manage.py test core.tests.HealthCheckTestCase
```

## Deployment

### Production Settings

1. Set `DEBUG=False` in `.env`
2. Update `ALLOWED_HOSTS` with your domain
3. Use a production database (PostgreSQL recommended)
4. Set up proper CORS origins
5. Use environment variables for all sensitive data
6. Enable HTTPS

### Deployment Platforms

- **Google Cloud Platform**: App Engine or Cloud Run
- **AWS**: Elastic Beanstalk or EC2
- **Heroku**: Simple deployment with Heroku CLI

## Security Considerations

1. **Never commit** `serviceAccountKey.json` to version control
2. Keep `.env` file secure and out of version control
3. Use strong `SECRET_KEY` in production
4. Enable HTTPS in production
5. Configure proper CORS origins
6. Implement rate limiting for APIs
7. Add authentication for production use

## Integration with Other Components

### Unity/Flutter Integration

1. Unity/Flutter writes commands to `device_commands` collection
2. Unity/Flutter listens to `device_states` collection for updates
3. Unity/Flutter can call API endpoints for real-time data

### AI/ML Specialist Integration

1. Share `serviceAccountKey.json` securely
2. AI specialist enhances `core/ai_logic.py`
3. Place trained models in `core/ml_models/` directory
4. Update `ai_logic.py` to load and use models

## Troubleshooting

### Firebase Connection Issues
- Verify `serviceAccountKey.json` path is correct
- Check Firebase project permissions
- Ensure Firestore is enabled in Firebase Console

### Import Errors
- Ensure virtual environment is activated
- Run `pip install -r requirements.txt`

### Port Already in Use
```bash
python manage.py runserver 8001
```

## Contributing

1. Create a feature branch
2. Make your changes
3. Write tests
4. Submit a pull request

## License

[Your License Here]

## Support

For issues and questions, please contact the development team.
