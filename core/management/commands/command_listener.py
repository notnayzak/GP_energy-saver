"""
Django Management Command to Listen for Device Commands from Firebase
Run with: python manage.py listen_device_commands
"""

from django.core.management.base import BaseCommand
from core.firebase_config import db
from firebase_admin import firestore
import time


class Command(BaseCommand):
    help = 'Listen for device commands from Firebase and update device states'

    def handle(self, *args, **options):
        self.stdout.write(self.style.SUCCESS('Starting device command listener...'))
        self.stdout.write(self.style.WARNING('Listening for commands. Press Ctrl+C to stop.'))
        
        # Set up the listener
        col_ref = db.collection('device_commands')
        
        # Callback function for new commands
        def on_snapshot(col_snapshot, changes, read_time):
            for change in changes:
                if change.type.name == 'ADDED':
                    self._process_command(change.document)
        
        # Watch the collection
        col_watch = col_ref.on_snapshot(on_snapshot)
        
        try:
            # Keep the listener running
            while True:
                time.sleep(1)
        except KeyboardInterrupt:
            self.stdout.write(self.style.SUCCESS('\nStopped command listener.'))
            col_watch.unsubscribe()

    def _process_command(self, doc):
        """Process a device command and update device state"""
        try:
            command_data = doc.to_dict()
            appliance_id = command_data.get('appliance_id')
            command = command_data.get('command')
            source = command_data.get('source', 'Unknown')
            
            if not appliance_id or not command:
                self.stdout.write(self.style.ERROR('Invalid command: missing appliance_id or command'))
                return
            
            self.stdout.write(self.style.SUCCESS(
                f'Processing command for {appliance_id}: {command} from {source}'
            ))
            
            # Update device state in Firebase
            device_state_ref = db.collection('device_states').document(appliance_id)
            
            new_state = {
                'status': command,
                'last_updated': firestore.SERVER_TIMESTAMP,
            }
            
            # Add any additional parameters from the command
            for key in ['temperature', 'fan_speed', 'brightness', 'mode']:
                if key in command_data:
                    new_state[key] = command_data[key]
            
            device_state_ref.set(new_state, merge=True)
            
            self.stdout.write(self.style.SUCCESS(f'Updated state for {appliance_id}'))
            
            # Optionally delete the processed command
            doc.reference.delete()
            self.stdout.write(f'Deleted processed command for {appliance_id}')
            
        except Exception as e:
            self.stdout.write(self.style.ERROR(f'Error processing command: {e}'))