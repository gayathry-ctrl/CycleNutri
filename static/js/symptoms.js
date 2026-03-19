document.addEventListener('DOMContentLoaded', function() {
    const symptomsForm = document.getElementById('symptomsForm');

    if (symptomsForm) {
        symptomsForm.addEventListener('submit', handleSymptomsSubmit);
    }
});

async function handleSymptomsSubmit(e) {
    e.preventDefault();

    const symptoms = [
        'cramps', 'bloating', 'fatigue', 'headache', 'acne',
        'breast_tenderness', 'back_pain', 'nausea', 'dizziness', 'joint_pain',
        'mood_swings', 'anxiety', 'irritability', 'depression',
        'insomnia', 'excessive_sleepiness'
    ];

    const data = {};
    let symptomScore = 0;

    symptoms.forEach(key => {
        const value = parseInt(document.getElementById(key).value, 10) || 0;
        data[key] = value;
        symptomScore += value;
    });

    data.cravings = document.getElementById('cravings').value.trim();
    data.symptom_score = symptomScore;

    if (symptomScore === 0 && !data.cravings) {
        showMessage('You can continue with no symptoms selected, but consider logging at least one symptom or craving for better recommendations.', 'error');
        return;
    }

    try {
        const response = await fetch('/api/symptoms', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify(data)
        });

        const result = await response.json();

        if (response.ok) {
            showMessage('Symptoms logged successfully.', 'success');
            setTimeout(() => {
                window.location.href = '/lifestyle';
            }, 1000);
        } else {
            showMessage(result.error || 'Failed to save symptoms.', 'error');
        }
    } catch (error) {
        console.error('Error:', error);
        showMessage('An error occurred. Please try again.', 'error');
    }
}

function showMessage(message, type) {
    const messageDiv = document.getElementById('message');
    messageDiv.textContent = message;
    messageDiv.className = `message ${type}`;
    messageDiv.classList.remove('hidden');

    if (type !== 'success') {
        setTimeout(() => {
            messageDiv.classList.add('hidden');
        }, 5000);
    }
}
