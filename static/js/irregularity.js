// irregularity.js - Handle irregularity calculator

document.addEventListener('DOMContentLoaded', function() {
    const calculateBtn = document.getElementById('calculateBtn');
    const continueBtn = document.getElementById('continueBtn');
    
    if (calculateBtn) {
        calculateBtn.addEventListener('click', calculateIrregularity);
    }
    
    if (continueBtn) {
        continueBtn.addEventListener('click', () => {
            window.location.href = '/symptoms';
        });
    }
});

// Calculate irregularity score
async function calculateIrregularity() {
    const cycleVariation = parseInt(document.getElementById('cycle_variation').value);
    
    if (isNaN(cycleVariation) || cycleVariation < 0) {
        showMessage('Please enter a valid cycle variation!', 'error');
        return;
    }
    
    try {
        // Send to backend
        const response = await fetch('/api/calculate_irregularity', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({
                cycle_variation: cycleVariation
            })
        });
        
        const result = await response.json();
        
        if (response.ok) {
            displayResults(result);
        } else {
            showMessage(result.error || 'Calculation failed!', 'error');
        }
        
    } catch (error) {
        console.error('Error:', error);
        showMessage('An error occurred. Please try again.', 'error');
    }
}

// Display results
function displayResults(result) {
    const resultSection = document.getElementById('resultSection');
    const scoreValue = document.getElementById('scoreValue');
    const badge = document.getElementById('classificationBadge');
    const explanation = document.getElementById('explanationText');
    
    // Show result section
    resultSection.classList.remove('hidden');
    
    // Display score
    scoreValue.textContent = result.regularity_score;
    
    // Display classification with color
    badge.textContent = result.classification;
    badge.className = 'classification-badge ' + result.classification.toLowerCase().replace(/ /g, '-');
    
    // Display explanation
    explanation.textContent = result.explanation;
    
    // Scroll to results
    resultSection.scrollIntoView({ behavior: 'smooth' });
}

// Show message
function showMessage(message, type) {
    const messageDiv = document.getElementById('message');
    messageDiv.textContent = message;
    messageDiv.className = 'message ' + type;
    messageDiv.classList.remove('hidden');
    
    setTimeout(() => {
        messageDiv.classList.add('hidden');
    }, 5000);
}