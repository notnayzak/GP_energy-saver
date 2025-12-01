# AI Saver Energy - Django Backend

Complete Django backend with Firebase integration for the AI Saver Energy project.

## Project Structure

```
ai_saver_energy/
├── ai_saver_energy/           # Main project folder
│   ├── settings.py            # Django settings
│   ├── urls.py               # Main URL configuration
│   └── wsgi.py
├── energy_api/               # Main API app
│   ├── firebase_config.py    # Firebase initialization
│   ├── synthetic_data.py     # Data generation logic
│   ├── command_processor.py  # Command listener
│   ├── views.py             # API endpoints
│   ├── urls.py              # API URL routes
│   └── management/          # Django commands
│       └── commands/
│           ├── run_data_generator.py
│           └── start_command_listener.py
├── serviceAccountKey.json    # Firebase credentials (DO NOT COMMIT!)
├── requirements.txt
└── manage.py
```

## Setup Instructions

### 1. Prerequisites
- Python 3.8+
- Firebase project created
- `serviceAccountKey.json` downloaded from Firebase

### 2. Installation

```bash
# Create virtual environment
python -m venv venv

# Activate virtual environment
# On Windows:
venv\Scripts\activate
# On Mac/Linux:
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt
```

### 3. Firebase Setup

1. Go to Firebase Console → Project Settings
2. Navigate to Service Accounts tab
3. Click "Generate New Private Key"
4. Save as `serviceAccountKey.json` in project root
5. **IMPORTANT**: Add to `.gitignore` to keep it secure!

### 4. Django Configuration

```bash
# Run migrations
python manage.py migrate

# Create superuser (optional)
python manage.py createsuperuser

# Initialize device states in Firebase
python manage.py shell
>>> from energy_api.synthetic_data import initialize_device_states
>>> initialize_device_states()
>>> exit()
```

### 5. Running the Backend

**Option A: Run everything manually in separate terminals**

Terminal 1 - Django Server:
```bash
python manage.py runserver
```

Terminal 2 - Data Generator:
```bash
python manage.py run_data_generator --interval 10
```

Terminal 3 - Command Listener (optional):
```bash
python manage.py start_command_listener
```

**Option B: Quick test without background processes**

Just run the Django server and use the API endpoints to manually trigger data generation.

## API Endpoints

### 1. Initialize Devices
```http
POST http://localhost:8000/api/initialize-devices/
```

### 2. Generate Synthetic Data (Manual)
```http
POST http://localhost:8000/api/generate-data/
```

### 3. Control Device
```http
POST http://localhost:8000/api/device-control/
Content-Type: application/json

{
  "appliance_id": "AC_001",
  "command": "on",
  "temperature": 24,
  "fan_speed": "medium"
}
```

### 4. Get Device States
```http
GET http://localhost:8000/api/device-states/
```

Response:
```json
{
  "AC_001": {
    "status": "on",
    "temperature": 24,
    "fan_speed": "medium",
    "last_updated": "..."
  },
  "Light_001": {
    "status": "off",
    "last_updated": "..."
  }
}
```

### 5. Get Energy Readings
```http
GET http://localhost:8000/api/energy-readings/?limit=50
GET http://localhost:8000/api/energy-readings/?appliance_id=AC_001&limit=20
```

### 6. Get AI Recommendations
```http
GET http://localhost:8000/api/ai-recommendations/
```

Response:
```json
{
  "timestamp": "2024-01-15T10:30:00",
  "recommendations": [
    {
      "timestamp": "2024-01-15T10:30:00",
      "appliance_id": "AC_001",
      "text": "Living Room AC has been running for an extended period...",
      "action_suggestion": "AdjustTemperature",
      "priority": "medium",
      "potential_savings_watts": 350
    }
  ]
}
```

## Firebase Collections Structure

### energy_readings
```json
{
  "timestamp": "2024-01-15T10:30:00",
  "appliance_id": "AC_001",
  "power_watts": 1450.50,
  "status": "on",
  "room": "LivingRoom",
  "appliance_name": "Living Room AC"
}
```

### device_states (Document ID = appliance_id)
```json
{
  "status": "on",
  "temperature": 24,
  "fan_speed": "medium",
  "last_updated": "2024-01-15T10:30:00",
  "appliance_name": "Living Room AC",
  "room": "LivingRoom"
}
```

### device_commands (Used by Flutter/Unity)
```json
{
  "timestamp": "2024-01-15T10:30:00",
  "appliance_id": "AC_001",
  "command": "on",
  "source": "UnityApp",
  "temperature": 24,
  "fan_speed": "medium"
}
```

## Appliances Configuration

The system comes with these pre-configured appliances:
- **AC_001**: Living Room AC (1000-2500W)
- **AC_002**: Bedroom AC (800-2000W)
- **Light_001**: Living Room Light (50-150W)
- **Light_002**: Bedroom Light (40-100W)
- **Light_003**: Kitchen Light (60-120W)
- **Fridge_001**: Kitchen Fridge (80-180W)
- **TV_001**: Living Room TV (100-300W)
- **Washer_001**: Washing Machine (500-1500W)

To add more appliances, edit `APPLIANCES` dictionary in `energy_api/synthetic_data.py`.

## Integration with Flutter/Unity

### For Unity/Flutter to control devices:

**Option 1**: Write to `device_commands` collection (if listener is running)
**Option 2**: Call the REST API endpoint `/api/device-control/`

### For Unity/Flutter to read device states:

Listen to the `device_states` collection in Firebase. Updates happen in real-time.

### For Unity/Flutter to get recommendations:

Call `/api/ai-recommendations/` endpoint periodically.

## AI Integration Notes

The current AI recommendation system is a **placeholder**. To integrate real AI models:

1. Place your trained models (`.pkl` files) in `energy_api/models/`
2. Load models when the server starts in `views.py`
3. Replace the `generate_recommendations()` method in `AIRecommendationsView`
4. Import and use AI functions provided by AI/ML specialist

Example:
```python
# In views.py
import joblib

# Load at startup
anomaly_detector = joblib.load('energy_api/models/anomaly_detector_ac.pkl')

# Use in generate_recommendations()
predictions = anomaly_detector.predict(processed_data)
```

## Security Considerations

### For Development:
- `ALLOWED_HOSTS = ['*']` and `CORS_ALLOW_ALL_ORIGINS = True` are enabled
- These are **NOT secure** for production!

### For Production:
1. Set `DEBUG = False`
2. Configure proper `ALLOWED_HOSTS`
3. Configure CORS properly:
```python
CORS_ALLOWED_ORIGINS = [
    "https://your-flutter-app.com",
    "https://your-unity-app.com",
]
```
4. Enable HTTPS
5. Use environment variables for secrets
6. Implement proper authentication (Token/JWT)
7. Set up Firebase security rules

## Deployment

### Deploy to Google Cloud Platform:

```bash
# Install Google Cloud SDK, then:
gcloud init
gcloud app deploy
```

### Deploy to Heroku:

```bash
# Install Heroku CLI, then:
heroku create your-app-name
git push heroku main
```

### Environment Variables for Production:

Create `.env` file:
```
SECRET_KEY=your-secret-key
DEBUG=False
FIREBASE_CRED_PATH=/path/to/serviceAccountKey.json
```

## Troubleshooting

### Firebase not initialized
- Check `serviceAccountKey.json` exists and path is correct
- Verify Firebase Admin SDK is installed
- Check Firebase project settings

### Data not generating
- Ensure device states are initialized: `POST /api/initialize-devices/`
- Check Firebase permissions
- Run data generator manually: `POST /api/generate-data/`

### Command listener not working
- Verify Firebase listener is running
- Check Firebase database rules allow read/write
- Monitor console for error messages

## Support

For issues or questions:
1. Check Firebase Console for data
2. Check Django console for error logs
3. Test API endpoints with Postman/curl
4. Verify `serviceAccountKey.json` permissions

## Next Steps

1. ✅ Set up Firebase project
2. ✅ Install dependencies
3. ✅ Add serviceAccountKey.json
4. ✅ Initialize device states
5. ✅ Test API endpoints
6. 🔄 Integrate with Flutter/Unity
7. 🔄 Integrate real AI models
8. 🔄 Deploy to production