let cycleLengthChart = null;
let symptomChart = null;
let variationChart = null;

document.addEventListener('DOMContentLoaded', function() {
    loadHistory();
});

async function loadHistory() {
    const loadingSpinner = document.getElementById('loadingSpinner');
    const historyContent = document.getElementById('historyContent');
    const noDataMessage = document.getElementById('noDataMessage');

    try {
        const response = await fetch('/api/history');
        const data = await response.json();

        if (response.ok && data.records && data.records.length > 0) {
            loadingSpinner.classList.add('hidden');
            historyContent.classList.remove('hidden');

            displaySummary(data.summary || {});
            displayInsights(data.insights || []);
            displayCycleLengthChart(data.records);
            displaySymptomChart(data.records);
            displayVariationChart(data.records);
            displayHistoryTable(data.records);
        } else {
            loadingSpinner.classList.add('hidden');
            noDataMessage.classList.remove('hidden');
        }
    } catch (error) {
        console.error('Error loading history:', error);
        loadingSpinner.classList.add('hidden');
        noDataMessage.classList.remove('hidden');
    }
}

function displaySummary(summary) {
    document.getElementById('totalRecords').textContent = summary.total_records ?? 0;
    document.getElementById('avgCycleLength').textContent = summary.average_cycle_length ? `${summary.average_cycle_length} days` : '-';
    document.getElementById('avgSymptoms').textContent = summary.average_symptom_score !== null && summary.average_symptom_score !== undefined
        ? `${summary.average_symptom_score}/18`
        : '-';
    document.getElementById('regularityRate').textContent = summary.regularity_rate ? `${summary.regularity_rate}%` : '-';
}

function displayInsights(insights) {
    const list = document.getElementById('historyInsights');
    list.innerHTML = '';

    insights.forEach(item => {
        const li = document.createElement('li');
        li.textContent = item;
        list.appendChild(li);
    });
}

function displayCycleLengthChart(records) {
    const ctx = document.getElementById('cycleLengthChart').getContext('2d');
    const ordered = [...records].reverse();

    if (cycleLengthChart) {
        cycleLengthChart.destroy();
    }

    cycleLengthChart = new Chart(ctx, {
        type: 'line',
        data: {
            labels: ordered.map(r => formatDate(r.date)),
            datasets: [{
                label: 'Cycle Length (days)',
                data: ordered.map(r => r.cycle_length),
                borderColor: '#d81b60',
                backgroundColor: 'rgba(216, 27, 96, 0.12)',
                borderWidth: 3,
                tension: 0.3,
                fill: true
            }]
        },
        options: buildChartOptions('Days', 20, 45)
    });
}

function displaySymptomChart(records) {
    const ctx = document.getElementById('symptomChart').getContext('2d');
    const ordered = [...records].reverse();

    if (symptomChart) {
        symptomChart.destroy();
    }

    symptomChart = new Chart(ctx, {
        type: 'line',
        data: {
            labels: ordered.map(r => formatDate(r.date)),
            datasets: [{
                label: 'Symptom Severity Score',
                data: ordered.map(r => r.symptom_score || 0),
                borderColor: '#ff7043',
                backgroundColor: 'rgba(255, 112, 67, 0.12)',
                borderWidth: 3,
                tension: 0.3,
                fill: true
            }]
        },
        options: buildChartOptions('Score', 0, 18)
    });
}

function displayVariationChart(records) {
    const ctx = document.getElementById('variationChart').getContext('2d');
    const ordered = [...records].reverse();

    if (variationChart) {
        variationChart.destroy();
    }

    variationChart = new Chart(ctx, {
        type: 'bar',
        data: {
            labels: ordered.map(r => formatDate(r.date)),
            datasets: [{
                label: 'Cycle Variation (days)',
                data: ordered.map(r => r.cycle_variation || 0),
                backgroundColor: '#8e24aa',
                borderRadius: 10,
                maxBarThickness: 40
            }]
        },
        options: buildChartOptions('Days', 0, 15)
    });
}

function displayHistoryTable(records) {
    const tableBody = document.getElementById('historyTableBody');
    tableBody.innerHTML = '';

    records.forEach(record => {
        const row = document.createElement('tr');
        row.innerHTML = `
            <td>${formatDate(record.date)}</td>
            <td>${record.cycle_length} days</td>
            <td>${record.cycle_variation || 0} days</td>
            <td>${record.phase || 'N/A'}</td>
            <td><span class="prediction-tag ${getPredictionClass(record.prediction)}">${record.prediction || 'N/A'}</span></td>
            <td>${record.symptom_score || 0}/18</td>
        `;
        tableBody.appendChild(row);
    });
}

function buildChartOptions(yLabel, min, max) {
    return {
        responsive: true,
        maintainAspectRatio: true,
        plugins: {
            legend: {
                display: true,
                position: 'top'
            }
        },
        scales: {
            y: {
                beginAtZero: min === 0,
                min: min,
                max: max,
                title: {
                    display: true,
                    text: yLabel
                }
            },
            x: {
                title: {
                    display: true,
                    text: 'Date'
                }
            }
        }
    };
}

function formatDate(dateString) {
    const date = new Date(dateString);
    const options = { month: 'short', day: 'numeric', year: 'numeric' };
    return date.toLocaleDateString('en-US', options);
}

function getPredictionClass(prediction) {
    if (prediction === 'Regular') return 'regular';
    if (prediction === 'Mildly Irregular') return 'mildly-irregular';
    if (prediction === 'Highly Irregular') return 'highly-irregular';
    return '';
}
