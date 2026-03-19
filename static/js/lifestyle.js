document.addEventListener('DOMContentLoaded', function() {
    const lifestyleForm = document.getElementById('lifestyleForm');

    if (lifestyleForm) {
        lifestyleForm.addEventListener('submit', handleLifestyleSubmit);
    }
});

async function handleLifestyleSubmit(e) {
    e.preventDefault();

    const sleepHours = parseFloat(document.getElementById('sleep_hours').value);
    const exerciseValue = document.getElementById('exercise').value;
    const stressValue = document.getElementById('stress').value;
    const waterIntake = parseInt(document.getElementById('water_intake').value, 10);
    const dietType = document.getElementById('diet_type').value;
    const caffeine = parseInt(document.getElementById('caffeine').value || '0', 10);
    const alcohol = parseInt(document.getElementById('alcohol').value || '0', 10);

    if (Number.isNaN(sleepHours) || sleepHours < 2 || sleepHours > 12) {
        showMessage('Sleep hours must be between 2 and 12.', 'error');
        return;
    }

    if (exerciseValue === '' || stressValue === '' || !dietType) {
        showMessage('Please complete all required fields.', 'error');
        return;
    }

    if (Number.isNaN(waterIntake) || waterIntake < 0 || waterIntake > 15) {
        showMessage('Water intake must be between 0 and 15 glasses per day.', 'error');
        return;
    }

    const exercise = parseInt(exerciseValue, 10);
    const stress = parseInt(stressValue, 10);

    let lifestyleScore = 0;

    if (sleepHours >= 7 && sleepHours <= 9) {
        lifestyleScore += 30;
    } else if (sleepHours >= 6) {
        lifestyleScore += 20;
    } else if (sleepHours >= 5) {
        lifestyleScore += 10;
    }

    lifestyleScore += exercise * 8;
    lifestyleScore += (3 - stress) * 7;

    if (waterIntake >= 8) {
        lifestyleScore += 15;
    } else if (waterIntake >= 6) {
        lifestyleScore += 10;
    } else if (waterIntake >= 4) {
        lifestyleScore += 5;
    }

    if (caffeine > 3) {
        lifestyleScore -= 5;
    } else if (caffeine > 1) {
        lifestyleScore -= 2;
    }

    if (alcohol > 7) {
        lifestyleScore -= 5;
    } else if (alcohol > 3) {
        lifestyleScore -= 2;
    }

    lifestyleScore = Math.max(0, Math.min(100, lifestyleScore));

    const data = {
        sleep_hours: sleepHours,
        exercise,
        stress,
        water_intake: waterIntake,
        diet_type: dietType,
        caffeine,
        alcohol,
        lifestyle_score: lifestyleScore
    };

    try {
        const response = await fetch('/api/lifestyle', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify(data)
        });

        const result = await response.json();

        if (response.ok) {
            showMessage('Lifestyle data saved successfully.', 'success');
            setTimeout(() => {
                window.location.href = '/dashboard';
            }, 1000);
        } else {
            showMessage(result.error || 'Failed to save lifestyle data.', 'error');
        }
    } catch (error) {
        console.error('Error saving lifestyle data:', error);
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
