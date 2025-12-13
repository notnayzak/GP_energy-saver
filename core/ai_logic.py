"""
AI Logic Module for Energy Saving Recommendations
This module analyzes energy consumption data and device states to generate recommendations.
The AI/ML Specialist will enhance this with trained models.
"""

from datetime import datetime, timedelta
from collections import defaultdict


def generate_recommendations(energy_data, device_states):
    """
    Generate energy saving recommendations based on current data
    
    Args:
        energy_data: List of recent energy readings
        device_states: Dictionary of current device states
    
    Returns:
        List of recommendation dictionaries
    """
    recommendations = []
    
    # Analyze each device
    device_consumption = _analyze_device_consumption(energy_data)
    
    for appliance_id, metrics in device_consumption.items():
        device_state = device_states.get(appliance_id, {})
        
        # Check if device is on
        if device_state.get('status') == 'on':
            # High consumption check
            if metrics['avg_power'] > 2000:
                recommendations.append({
                    'appliance_id': appliance_id,
                    'text': f"{appliance_id} is consuming high power ({metrics['avg_power']:.0f}W). Consider reducing usage or checking efficiency.",
                    'action_suggestion': 'ReduceUsage',
                    'priority': 'high'
                })
            
            # Long runtime check (if device has been on for extended period)
            if metrics['readings_count'] > 100:  # Assuming 10 sec intervals = ~16 minutes
                recommendations.append({
                    'appliance_id': appliance_id,
                    'text': f"{appliance_id} has been running for an extended period. Consider turning it off if not needed.",
                    'action_suggestion': 'TurnOff',
                    'priority': 'medium'
                })
        
        # Standby power check
        if device_state.get('status') == 'off' and metrics['avg_power'] > 10:
            recommendations.append({
                'appliance_id': appliance_id,
                'text': f"{appliance_id} is consuming standby power ({metrics['avg_power']:.1f}W). Consider unplugging when not in use.",
                'action_suggestion': 'Unplug',
                'priority': 'low'
            })
    
    # AC-specific recommendations
    for appliance_id in device_states:
        if 'AC' in appliance_id.upper():
            device_state = device_states[appliance_id]
            if device_state.get('status') == 'on':
                temp = device_state.get('temperature', 24)
                
                if temp < 22:
                    recommendations.append({
                        'appliance_id': appliance_id,
                        'text': f"AC temperature is set to {temp}°C. Increasing to 24°C can save 10-15% energy.",
                        'action_suggestion': 'IncreaseTemp',
                        'priority': 'medium'
                    })
    
    # General energy saving tips
    if len(recommendations) == 0:
        recommendations.append({
            'appliance_id': 'general',
            'text': 'Your energy consumption looks optimal. Keep up the good work!',
            'action_suggestion': 'None',
            'priority': 'info'
        })
    
    return recommendations


def _analyze_device_consumption(energy_data):
    """Analyze consumption patterns for each device"""
    device_metrics = defaultdict(lambda: {
        'total_power': 0,
        'readings_count': 0,
        'avg_power': 0
    })
    
    for reading in energy_data:
        appliance_id = reading.get('appliance_id')
        power_watts = reading.get('power_watts', 0)
        
        device_metrics[appliance_id]['total_power'] += power_watts
        device_metrics[appliance_id]['readings_count'] += 1
    
    # Calculate averages
    for appliance_id in device_metrics:
        metrics = device_metrics[appliance_id]
        if metrics['readings_count'] > 0:
            metrics['avg_power'] = metrics['total_power'] / metrics['readings_count']
    
    return device_metrics


def load_ml_models():
    """
    Load pre-trained ML models
    This will be implemented by the AI/ML Specialist
    """
    # TODO: Load anomaly detection models
    # TODO: Load prediction models
    pass


def detect_anomalies(energy_data, device_id):
    """
    Detect anomalies in energy consumption using ML models
    This will be implemented by the AI/ML Specialist
    """
    # TODO: Implement anomaly detection
    pass


def predict_consumption(device_id, timeframe):
    """
    Predict future energy consumption
    This will be implemented by the AI/ML Specialist
    """
    # TODO: Implement consumption prediction
    pass