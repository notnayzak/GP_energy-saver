from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from firebase_admin import firestore
from .firebase_config import db
from .ai_logic import generate_recommendations
from datetime import datetime, timedelta


class HealthCheckView(APIView):
    """Health check endpoint"""
    
    def get(self, request):
        return Response({
            'status': 'healthy',
            'timestamp': datetime.now().isoformat(),
            'service': 'AI Saver Energy Backend'
        })


class DeviceControlView(APIView):
    """Handle device control commands"""
    
    def post(self, request):
        """
        Process device control command
        Expected JSON: {
            "appliance_id": "AC_001",
            "command": "on",
            "source": "UnityApp",
            "temperature": 24,  # optional
            "fan_speed": "medium"  # optional
        }
        """
        try:
            appliance_id = request.data.get('appliance_id')
            command = request.data.get('command')
            source = request.data.get('source', 'API')
            
            if not appliance_id or not command:
                return Response(
                    {'error': 'appliance_id and command are required'},
                    status=status.HTTP_400_BAD_REQUEST
                )
            
            # Update device state in Firebase
            device_state_ref = db.collection('device_states').document(appliance_id)
            
            new_state = {
                'status': command,
                'last_updated': firestore.SERVER_TIMESTAMP,
            }
            
            # Add optional parameters
            if 'temperature' in request.data:
                new_state['temperature'] = request.data['temperature']
            if 'fan_speed' in request.data:
                new_state['fan_speed'] = request.data['fan_speed']
            
            device_state_ref.set(new_state, merge=True)
            
            # Log the command to device_commands collection
            db.collection('device_commands').add({
                'timestamp': firestore.SERVER_TIMESTAMP,
                'appliance_id': appliance_id,
                'command': command,
                'source': source
            })
            
            return Response({
                'message': 'Device control command processed successfully',
                'appliance_id': appliance_id,
                'command': command
            }, status=status.HTTP_200_OK)
            
        except Exception as e:
            return Response(
                {'error': str(e)},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )


class DeviceStatesView(APIView):
    """Get device states"""
    
    def get(self, request, device_id=None):
        """Get all device states or a specific device state"""
        try:
            if device_id:
                # Get specific device state
                doc = db.collection('device_states').document(device_id).get()
                if doc.exists:
                    data = doc.to_dict()
                    data['appliance_id'] = doc.id
                    return Response(data)
                else:
                    return Response(
                        {'error': 'Device not found'},
                        status=status.HTTP_404_NOT_FOUND
                    )
            else:
                # Get all device states
                docs = db.collection('device_states').stream()
                devices = []
                for doc in docs:
                    data = doc.to_dict()
                    data['appliance_id'] = doc.id
                    devices.append(data)
                
                return Response({'devices': devices})
                
        except Exception as e:
            return Response(
                {'error': str(e)},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )


class EnergyReadingsView(APIView):
    """Get energy readings"""
    
    def get(self, request):
        """
        Get energy readings with optional filters
        Query params:
        - appliance_id: Filter by appliance
        - limit: Number of records (default 100)
        - hours: Get readings from last N hours
        """
        try:
            appliance_id = request.query_params.get('appliance_id')
            limit = int(request.query_params.get('limit', 100))
            hours = request.query_params.get('hours')
            
            query = db.collection('energy_readings')
            
            # Filter by appliance if specified
            if appliance_id:
                query = query.where('appliance_id', '==', appliance_id)
            
            # Filter by time if specified
            if hours:
                time_threshold = datetime.now() - timedelta(hours=int(hours))
                query = query.where('timestamp', '>=', time_threshold)
            
            # Order by timestamp and limit
            query = query.order_by('timestamp', direction=firestore.Query.DESCENDING).limit(limit)
            
            docs = query.stream()
            readings = []
            for doc in docs:
                data = doc.to_dict()
                # Convert timestamp to string if it exists
                if 'timestamp' in data and data['timestamp']:
                    data['timestamp'] = data['timestamp'].isoformat()
                readings.append(data)
            
            return Response({
                'readings': readings,
                'count': len(readings)
            })
            
        except Exception as e:
            return Response(
                {'error': str(e)},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )


class AIRecommendationsView(APIView):
    """Get AI-generated energy saving recommendations"""
    
    def get(self, request):
        """Generate and return AI recommendations"""
        try:
            # Fetch latest energy data
            latest_energy_data = self._fetch_latest_energy_data()
            
            # Fetch current device states
            current_device_states = self._fetch_current_device_states()
            
            # Generate recommendations using AI logic
            recommendations = generate_recommendations(
                energy_data=latest_energy_data,
                device_states=current_device_states
            )
            
            # Store recommendations in Firebase
            for rec in recommendations:
                db.collection('ai_recommendations').add({
                    'timestamp': firestore.SERVER_TIMESTAMP,
                    'appliance_id': rec.get('appliance_id'),
                    'text': rec.get('text'),
                    'action_suggestion': rec.get('action_suggestion'),
                    'priority': rec.get('priority', 'medium')
                })
            
            return Response({
                'recommendations': recommendations,
                'count': len(recommendations),
                'timestamp': datetime.now().isoformat()
            })
            
        except Exception as e:
            return Response(
                {'error': str(e)},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )
    
    def _fetch_latest_energy_data(self):
        """Fetch latest energy readings from Firebase"""
        docs = db.collection('energy_readings').order_by(
            'timestamp', 
            direction=firestore.Query.DESCENDING
        ).limit(200).stream()
        
        return [doc.to_dict() for doc in docs]
    
    def _fetch_current_device_states(self):
        """Fetch current device states from Firebase"""
        docs = db.collection('device_states').stream()
        return {doc.id: doc.to_dict() for doc in docs}