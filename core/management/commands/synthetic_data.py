"""
Django Management Command to Generate Synthetic Energy Data
Run with: python manage.py generate_synthetic_data
"""

from django.core.management.base import BaseCommand
from core.firebase_config import db
from firebase_admin import firestore
import time
import random
from datetime import datetime


class Command(BaseCommand):
    help = 'Generate synthetic energy consumption data for simulation'

    def add_arguments(self, parser):
        parser.add_argument(
            '--interval',
            type=int,
            default=10,
            help='Interval in seconds between data generation (default: 10)'
        )
        parser.add_argument(
            '--once',
            action='store_true',
            help='Generate data once and exit (default: continuous)'
        )

    def handle(self, *args, **options):
        interval = options['interval']
        run_once = options['once']
        
        self.stdout.write(self.style.SUCCESS('Starting synthetic data generation...'))
        
        if run_once:
            self._generate_data()
            self.stdout.write(self.style.SUCCESS('Data generated once. Exiting.'))
        else:
            self.stdout.write(self.style.WARNING(f'Generating data every {interval} seconds. Press Ctrl+C to stop.'))
            try:
                while True:
                    self._generate_data()
                    time.sleep(interval)
            except KeyboardInterrupt:
                self.stdout.write(self.style.SUCCESS('\nStopped data generation.'))

    def _generate_data(self):
        """Generate synthetic data for all appliances"""
        
        # Define appliances with realistic power consumption ranges
        appliances = {
            "AC_001": {
                "room": "LivingRoom",
                "min_on_watts": 1000,
                "max_on_watts": 2500,
                "type": "air_conditioner"
            },
            "AC_002": {
                "room": "Bedroom",
                "min_on_watts": 800,
                "max_on_watts": 1800,
                "type": "air_conditioner"
            },
            "Light_001": {
                "room": "LivingRoom",
                "min_on_watts": 50,
                "max_on_watts": 150,
                "type": "light"
            },
            "Light_002": {
                "room": "Kitchen",
                "min_on_watts": 40,
                "max_on_watts": 120,
                "type": "light"
            },
            "Light_003": {
                "room": "Bedroom",
                "min_on_watts": 30,
                "max_on_watts": 100,
                "type": "light"
            },
            "Fridge_001": {
                "room": "Kitchen",
                "min_on_watts": 80,
                "max_on_watts": 180,
                "type": "refrigerator"
            },
            "TV_001": {
                "room": "LivingRoom",
                "min_on_watts": 100,
                "max_on_watts": 250,
                "type": "television"
            },
            "WashingMachine_001": {
                "room": "Utility",
                "min_on_watts": 500,
                "max_on_watts": 2000,
                "type": "washing_machine"
            }
        }
        
        # Get current device states from Firebase
        device_states = {}
        try:
            docs = db.collection('device_states').stream()
            device_states = {doc.id: doc.to_dict() for doc in docs}
        except Exception as e:
            self.stdout.write(self.style.WARNING(f'Could not fetch device states: {e}'))
        
        # Initialize device states if they don't exist
        current_hour = datetime.now().hour
        
        for app_id, details in appliances.items():
            # Get current status or determine realistic status based on time and appliance type
            if app_id in device_states:
                status = device_states[app_id].get('status', 'off')
            else:
                # Set realistic initial states
                status = self._get_realistic_status(details['type'], current_hour)
                
                # Initialize device state in Firebase
                initial_state = {
                    'status': status,
                    'last_updated': firestore.SERVER_TIMESTAMP,
                    'room': details['room'],
                    'type': details['type']
                }
                
                # Add type-specific fields
                if details['type'] == 'air_conditioner':
                    initial_state['temperature'] = 24
                    initial_state['fan_speed'] = 'medium'
                
                db.collection('device_states').document(app_id).set(initial_state)
            
            # Generate power consumption based on status
            if status == 'on':
                # Add some realistic variation
                base_power = random.uniform(details["min_on_watts"], details["max_on_watts"])
                
                # Add time-based variations
                if details['type'] == 'air_conditioner':
                    # ACs consume more during hot hours (12 PM - 6 PM)
                    if 12 <= current_hour <= 18:
                        base_power *= 1.2
                
                power_watts = base_power + random.uniform(-50, 50)  # Add noise
                power_watts = max(0, power_watts)  # Ensure non-negative
            else:
                # Standby power consumption
                if details['type'] == 'refrigerator':
                    # Fridge always consumes some power
                    power_watts = random.uniform(20, 60)
                else:
                    power_watts = random.uniform(0.5, 5)
            
            # Create energy reading document
            data = {
                "timestamp": firestore.SERVER_TIMESTAMP,
                "appliance_id": app_id,
                "power_watts": round(power_watts, 2),
                "status": status,
                "room": details["room"],
                "type": details["type"]
            }
            
            # Add to energy_readings collection
            try:
                db.collection('energy_readings').add(data)
                self.stdout.write(f"Generated data for {app_id}: {power_watts:.2f}W ({status})")
            except Exception as e:
                self.stdout.write(self.style.ERROR(f'Error adding data for {app_id}: {e}'))

    def _get_realistic_status(self, device_type, hour):
        """Determine realistic device status based on type and time"""
        
        if device_type == 'refrigerator':
            return 'on'  # Fridge is always on
        
        elif device_type == 'air_conditioner':
            # AC more likely on during daytime and evening
            if 10 <= hour <= 23:
                return 'on' if random.random() > 0.3 else 'off'
            else:
                return 'on' if random.random() > 0.7 else 'off'
        
        elif device_type == 'light':
            # Lights more likely on during evening/night
            if 18 <= hour <= 23 or 0 <= hour <= 6:
                return 'on' if random.random() > 0.4 else 'off'
            else:
                return 'off'
        
        elif device_type == 'television':
            # TV more likely on during evening
            if 18 <= hour <= 23:
                return 'on' if random.random() > 0.3 else 'off'
            else:
                return 'on' if random.random() > 0.7 else 'off'
        
        elif device_type == 'washing_machine':
            # Washing machine occasionally on
            return 'on' if random.random() > 0.85 else 'off'
        
        else:
            return 'off'