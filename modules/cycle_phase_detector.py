# cycle_phase_detector.py - Detect current menstrual cycle phase

from datetime import datetime, timedelta

def detect_cycle_phase(last_period_date, cycle_length):
    """
    Detect current cycle phase based on last period date
    
    Phases:
    - Menstrual: Day 1-5
    - Follicular: Day 6-13
    - Ovulation: Day 14-16
    - Luteal: Day 17-end of cycle
    
    Parameters:
    - last_period_date: str (YYYY-MM-DD format)
    - cycle_length: int (average cycle length in days)
    
    Returns:
    - dict: {
        'phase': str,
        'day': int,
        'description': str
      }
    """
    
    # Parse date
    if isinstance(last_period_date, str):
        last_period = datetime.strptime(last_period_date, '%Y-%m-%d')
    else:
        last_period = last_period_date
    
    # Calculate current day in cycle
    today = datetime.now()
    days_since = (today - last_period).days
    current_day = (days_since % cycle_length) + 1
    
    # Determine phase
    if 1 <= current_day <= 5:
        phase = 'Menstrual'
        description = f'Day {current_day} - Menstruation phase. Focus on iron-rich foods and rest.'
    elif 6 <= current_day <= 13:
        phase = 'Follicular'
        description = f'Day {current_day} - Follicular phase. Energy levels rising, good time for new activities.'
    elif 14 <= current_day <= 16:
        phase = 'Ovulation'
        description = f'Day {current_day} - Ovulation phase. Peak energy and fertility.'
    else:
        phase = 'Luteal'
        description = f'Day {current_day} - Luteal phase. May experience PMS symptoms, focus on complex carbs.'
    
    return {
        'phase': phase,
        'day': current_day,
        'description': description
    }


def predict_next_period(last_period_date, cycle_length):
    """
    Predict next period start date
    
    Parameters:
    - last_period_date: str (YYYY-MM-DD)
    - cycle_length: int
    
    Returns:
    - str: Next period date (YYYY-MM-DD)
    """
    
    if isinstance(last_period_date, str):
        last_period = datetime.strptime(last_period_date, '%Y-%m-%d')
    else:
        last_period = last_period_date
    
    next_period = last_period + timedelta(days=cycle_length)
    
    return next_period.strftime('%Y-%m-%d')


def calculate_average_cycle_length(period_logs):
    """
    Calculate average cycle length from period history
    
    Parameters:
    - period_logs: list of dicts with 'start_date'
    
    Returns:
    - int: Average cycle length, or 28 if insufficient data
    """
    
    if len(period_logs) < 2:
        return 28  # Default
    
    # Sort by date
    sorted_logs = sorted(period_logs, key=lambda x: x['start_date'])
    
    # Calculate gaps between periods
    gaps = []
    for i in range(1, len(sorted_logs)):
        prev_date = datetime.strptime(sorted_logs[i-1]['start_date'], '%Y-%m-%d')
        curr_date = datetime.strptime(sorted_logs[i]['start_date'], '%Y-%m-%d')
        gap = (curr_date - prev_date).days
        if 21 <= gap <= 45:  # Only include reasonable gaps
            gaps.append(gap)
    
    if gaps:
        return int(sum(gaps) / len(gaps))
    else:
        return 28