// =============================================
// CYCLE.JS - Handle Cycle Tracking Form
// UPDATED: Always redirect to symptoms (irregularity page removed)
// =============================================

document.addEventListener('DOMContentLoaded', function() {
    const cycleForm = document.getElementById('cycleForm');
    
    // Set max date to today (can't select future dates)
    const dateInput = document.getElementById('last_period_date');
    const today = new Date().toISOString().split('T')[0];
    dateInput.setAttribute('max', today);
    
    // Handle form submission
    if (cycleForm) {
        cycleForm.addEventListener('submit', handleCycleSubmit);
    }
});

// =============================================
// SUBMIT CYCLE DATA
// =============================================
async function handleCycleSubmit(e) {
    e.preventDefault();
    
    // Get form values
    const lastPeriodDate = document.getElementById('last_period_date').value;
    const cycleLength = parseInt(document.getElementById('cycle_length').value);
    const periodDuration = parseInt(document.getElementById('period_duration').value);
    
    // Get regularity radio button value
    const regularityRadio = document.querySelector('input[name="regularity"]:checked');
    
    // Validation: Check if date is selected
    if (!lastPeriodDate) {
        showMessage('Please select your last period start date!', 'error');
        return;
    }
    
    // Validation: Check cycle length range
    if (cycleLength < 21 || cycleLength > 45) {
        showMessage('Cycle length must be between 21 and 45 days!', 'error');
        return;
    }
    
    // Validation: Check period duration range
    if (periodDuration < 2 || periodDuration > 10) {
        showMessage('Period duration must be between 2 and 10 days!', 'error');
        return;
    }
    
    // Validation: Check if regularity is selected
    if (!regularityRadio) {
        showMessage('Please select how regular your periods are!', 'error');
        return;
    }
    
    const regularity = regularityRadio.value;
    
    // Calculate cycle_variation based on user's regularity selection
    let cycleVariation;
    if (regularity === 'Regular') {
        cycleVariation = 2; // Very consistent
    } else if (regularity === 'Slightly Irregular') {
        cycleVariation = 5; // Some variation
    } else { // Irregular
        cycleVariation = 10; // High variation
    }
    
    // Prepare data to send
    const data = {
        last_period_date: lastPeriodDate,
        cycle_length: cycleLength,
        period_duration: periodDuration,
        user_reported_regularity: regularity,
        cycle_variation: cycleVariation
    };
    
    try {
        // Send to backend
        const response = await fetch('/api/cycle', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify(data)
        });
        
        const result = await response.json();
        
        if (response.ok) {
            showMessage('Cycle data saved successfully!', 'success');
            
            // UPDATED: Always go to symptoms (irregularity page removed)
            setTimeout(() => {
                window.location.href = '/symptoms';
            }, 1000);
        } else {
            showMessage(result.error || 'Failed to save cycle data!', 'error');
        }
        
    } catch (error) {
        console.error('Error saving cycle data:', error);
        showMessage('An error occurred. Please try again.', 'error');
    }
}

// =============================================
// HELPER: Show Message
// =============================================
function showMessage(message, type) {
    const messageDiv = document.getElementById('message');
    messageDiv.textContent = message;
    messageDiv.className = 'message ' + type;
    messageDiv.classList.remove('hidden');
    
    if (type !== 'success') {
        setTimeout(() => {
            messageDiv.classList.add('hidden');
        }, 5000);
    }
}