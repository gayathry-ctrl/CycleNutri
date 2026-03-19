let currentMonth = new Date().getMonth();
let currentYear = new Date().getFullYear();
let periodData = [];
let predictedPeriod = null;
let latestCycle = null;
let selectedDate = toDateString(new Date());

document.addEventListener('DOMContentLoaded', function() {
    initCalendar();
    loadDashboard();
});

function initCalendar() {
    document.getElementById('prevMonth').addEventListener('click', () => {
        currentMonth--;
        if (currentMonth < 0) {
            currentMonth = 11;
            currentYear--;
        }
        renderCalendar();
    });

    document.getElementById('nextMonth').addEventListener('click', () => {
        currentMonth++;
        if (currentMonth > 11) {
            currentMonth = 0;
            currentYear++;
        }
        renderCalendar();
    });

    document.getElementById('jumpToday').addEventListener('click', () => {
        const today = new Date();
        currentMonth = today.getMonth();
        currentYear = today.getFullYear();
        selectedDate = toDateString(today);
        renderCalendar();
        updateSelectedDatePanel();
    });

    document.getElementById('useSelectedDate').addEventListener('click', fillCalendarFormFromSelectedDate);
    document.getElementById('calendarLogForm').addEventListener('submit', handleCalendarFormSubmit);
}

async function loadDashboard() {
    const loadingSpinner = document.getElementById('loadingSpinner');
    const dashboardContent = document.getElementById('dashboardContent');

    try {
        await loadPeriodData();

        const response = await fetch('/api/dashboard');
        const data = await response.json();

        loadingSpinner.classList.add('hidden');
        dashboardContent.classList.remove('hidden');
        displayUserName(data.user_name);

        if (data.message) {
            displayEmptyState(data.message);
            populateOverview();
            return;
        }

        displayCyclePhase(data.cycle_phase);
        displayPrediction(data.prediction, data.prediction_summary);
        displayNutrition(data.nutrition);
        displayCravings(data.cravings, data.alternatives);
        populateOverview(data.cycle_phase, data.prediction_summary);
    } catch (error) {
        console.error('Error:', error);
        loadingSpinner.classList.add('hidden');
        dashboardContent.classList.remove('hidden');
        displayEmptyState('Unable to load dashboard data right now.');
        populateOverview();
    }
}

async function loadPeriodData() {
    try {
        const response = await fetch('/api/get_periods');
        const data = await response.json();

        if (response.ok) {
            periodData = Array.isArray(data.periods) ? data.periods : [];
            predictedPeriod = data.predicted_period || null;
            latestCycle = data.latest_cycle || null;
            renderCalendar();
            displayPredictionBanner();
            renderRecentPeriods();
            updateSelectedDatePanel();
            populateOverview();
        }
    } catch (error) {
        console.error('Error loading periods:', error);
    }
}

function displayEmptyState(message) {
    document.getElementById('currentPhase').textContent = 'Complete your tracking';
    document.getElementById('phaseDescription').textContent = message;
    document.getElementById('phaseIcon').textContent = 'Cycle';
    document.getElementById('predictionBadge').textContent = 'Pending';
    document.getElementById('predictionBadge').className = 'prediction-badge';
    document.getElementById('predictionExplanation').textContent = 'Add cycle, symptoms, and lifestyle data to unlock your analysis.';
    document.getElementById('predictionDetails').classList.add('hidden');
    document.getElementById('nutritionContent').innerHTML = '<p>Nutrition recommendations will appear after you complete the forms.</p>';
    document.getElementById('cravingsCard').style.display = 'none';
}

function displayPredictionBanner() {
    const banner = document.getElementById('predictionBanner');

    if (!predictedPeriod) {
        banner.classList.add('hidden');
        return;
    }

    const text = document.getElementById('predictionText');
    const predictedDate = new Date(predictedPeriod.predicted_date);
    const today = new Date();
    const daysUntil = Math.ceil((predictedDate - today) / (1000 * 60 * 60 * 24));

    if (daysUntil > 0 && daysUntil <= 10) {
        text.textContent = `Your next predicted period starts in ${daysUntil} days on ${predictedDate.toLocaleDateString()}.`;
        banner.classList.remove('hidden');
    } else {
        banner.classList.add('hidden');
    }
}

function renderCalendar() {
    const monthNames = [
        'January', 'February', 'March', 'April', 'May', 'June',
        'July', 'August', 'September', 'October', 'November', 'December'
    ];

    document.getElementById('calendarMonthYear').textContent = `${monthNames[currentMonth]} ${currentYear}`;

    const firstDay = new Date(currentYear, currentMonth, 1).getDay();
    const daysInMonth = new Date(currentYear, currentMonth + 1, 0).getDate();
    const container = document.getElementById('calendarDays');
    container.innerHTML = '';

    for (let i = 0; i < firstDay; i++) {
        const empty = document.createElement('div');
        empty.classList.add('calendar-day', 'empty');
        container.appendChild(empty);
    }

    for (let day = 1; day <= daysInMonth; day++) {
        const dateStr = [
            currentYear,
            String(currentMonth + 1).padStart(2, '0'),
            String(day).padStart(2, '0')
        ].join('-');

        const meta = getDateMeta(dateStr);
        const cell = document.createElement('button');
        cell.type = 'button';
        cell.className = 'calendar-day';

        const markerHtml = meta.markerType
            ? `<span class="day-marker ${meta.markerType}" aria-hidden="true"></span>`
            : '<span class="day-marker empty" aria-hidden="true"></span>';

        cell.innerHTML = `<span class="day-number">${day}</span>${markerHtml}`;

        if (meta.isToday) cell.classList.add('today');
        if (meta.isSelected) cell.classList.add('selected');
        if (meta.isPeriod) cell.classList.add('period');
        if (meta.isPredicted) cell.classList.add('predicted');
        if (meta.isPeriodStart) cell.classList.add('period-start');

        cell.addEventListener('click', () => {
            selectedDate = dateStr;
            renderCalendar();
            updateSelectedDatePanel();
        });

        container.appendChild(cell);
    }
}

function getDateMeta(dateStr) {
    const periodEntry = findPeriodEntryByDate(dateStr);
    const predictedMeta = getPredictedRangeMeta(dateStr);

    return {
        isToday: dateStr === toDateString(new Date()),
        isSelected: dateStr === selectedDate,
        isPeriod: Boolean(periodEntry),
        isPeriodStart: Boolean(periodEntry && periodEntry.start_date === dateStr),
        isPredicted: predictedMeta.isPredicted,
        markerType: periodEntry ? 'logged' : (predictedMeta.isPredicted ? 'predicted' : '')
    };
}

function updateSelectedDatePanel() {
    const title = document.getElementById('selectedDateTitle');
    const badge = document.getElementById('selectedDateBadge');
    const summary = document.getElementById('selectedDateSummary');
    const facts = document.getElementById('selectedDateFacts');

    const periodEntry = findPeriodEntryByDate(selectedDate);
    const predictedMeta = getPredictedRangeMeta(selectedDate);
    const factItems = [];

    title.textContent = new Date(selectedDate).toLocaleDateString('en-US', {
        weekday: 'long',
        month: 'long',
        day: 'numeric',
        year: 'numeric'
    });

    if (periodEntry) {
        badge.textContent = 'Logged period';
        badge.className = 'date-status-pill status-period';
        summary.textContent = periodEntry.start_date === selectedDate
            ? 'This is the recorded start day of a logged period.'
            : 'This date falls within a logged period range.';
        if (periodEntry.duration) factItems.push(`Duration: ${periodEntry.duration} days`);
        if (periodEntry.notes) factItems.push(`Notes: ${periodEntry.notes}`);
    } else if (predictedMeta.isPredicted) {
        badge.textContent = 'Predicted period';
        badge.className = 'date-status-pill status-predicted';
        summary.textContent = 'This date falls inside your predicted next period window.';
    } else {
        badge.textContent = 'No period logged';
        badge.className = 'date-status-pill status-empty';
        summary.textContent = 'No period is logged for this date yet. You can add one below.';
    }

    const cycleDay = calculateCycleDayForDate(selectedDate);
    if (cycleDay !== null) factItems.push(`Cycle day: Day ${cycleDay}`);

    facts.innerHTML = '';
    factItems.forEach(item => {
        const li = document.createElement('li');
        li.textContent = item;
        facts.appendChild(li);
    });

    fillCalendarFormFromSelectedDate();
}

function fillCalendarFormFromSelectedDate() {
    const entry = findPeriodEntryByDate(selectedDate);
    document.getElementById('calendarStartDate').value = entry ? entry.start_date : selectedDate;
    document.getElementById('calendarEndDate').value = entry ? (entry.end_date || entry.start_date) : selectedDate;
    document.getElementById('calendarNotes').value = entry ? (entry.notes || '') : '';
}

async function handleCalendarFormSubmit(e) {
    e.preventDefault();

    const startDate = document.getElementById('calendarStartDate').value;
    const endDate = document.getElementById('calendarEndDate').value || startDate;
    const notes = document.getElementById('calendarNotes').value.trim();

    if (!startDate) {
        showCalendarMessage('Please choose a start date.', 'error');
        return;
    }

    if (new Date(endDate) < new Date(startDate)) {
        showCalendarMessage('End date cannot be earlier than start date.', 'error');
        return;
    }

    if (dayDiffInclusive(startDate, endDate) > 12) {
        showCalendarMessage('Please keep one period log to 12 days or less.', 'error');
        return;
    }

    try {
        const response = await fetch('/api/log_period', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ start_date: startDate, end_date: endDate, notes })
        });

        const result = await response.json();
        if (!response.ok) {
            showCalendarMessage(result.error || 'Unable to save period right now.', 'error');
            return;
        }

        selectedDate = startDate;
        const saved = new Date(startDate);
        currentMonth = saved.getMonth();
        currentYear = saved.getFullYear();
        showCalendarMessage('Period log saved successfully.', 'success');
        await loadPeriodData();
    } catch (error) {
        console.error(error);
        showCalendarMessage('Unable to save period right now.', 'error');
    }
}

function renderRecentPeriods() {
    const container = document.getElementById('recentPeriodsList');
    if (!periodData.length) {
        container.innerHTML = '<p class="muted-text">No period logs yet. Select a date and create your first log.</p>';
        return;
    }

    container.innerHTML = '';
    periodData.slice(0, 5).forEach(period => {
        const item = document.createElement('button');
        item.type = 'button';
        item.className = 'recent-period-item';
        item.innerHTML = `<strong>${formatShortDate(period.start_date)}</strong><span>${formatShortDate(period.end_date || period.start_date)}${period.duration ? ` - ${period.duration} days` : ''}</span>`;
        item.addEventListener('click', () => {
            selectedDate = period.start_date;
            const selected = new Date(period.start_date);
            currentMonth = selected.getMonth();
            currentYear = selected.getFullYear();
            renderCalendar();
            updateSelectedDatePanel();
        });
        container.appendChild(item);
    });
}

function findPeriodEntryByDate(dateStr) {
    return periodData.find(period => {
        const start = new Date(period.start_date);
        const end = new Date(period.end_date || period.start_date);
        const check = new Date(dateStr);
        return check >= start && check <= end;
    }) || null;
}

function getPredictedRangeMeta(dateStr) {
    if (!predictedPeriod) return { isPredicted: false, start: null, end: null };

    const start = predictedPeriod.predicted_date;
    const startDate = new Date(start);
    const endDate = new Date(startDate);
    endDate.setDate(startDate.getDate() + ((predictedPeriod.expected_duration || 5) - 1));
    const end = toDateString(endDate);

    return {
        isPredicted: new Date(dateStr) >= new Date(start) && new Date(dateStr) <= new Date(end),
        start,
        end
    };
}

function calculateCycleDayForDate(dateStr) {
    if (!latestCycle || !latestCycle.last_period_date || !latestCycle.cycle_length) return null;

    const start = new Date(latestCycle.last_period_date);
    const target = new Date(dateStr);
    const diffDays = Math.floor((target - start) / (1000 * 60 * 60 * 24));
    const cycleLength = parseInt(latestCycle.cycle_length, 10);
    if (Number.isNaN(diffDays) || Number.isNaN(cycleLength) || cycleLength <= 0) return null;

    return ((diffDays % cycleLength) + cycleLength) % cycleLength + 1;
}

function dayDiffInclusive(startDate, endDate) {
    return Math.floor((new Date(endDate) - new Date(startDate)) / (1000 * 60 * 60 * 24)) + 1;
}

function toDateString(date) {
    return [date.getFullYear(), String(date.getMonth() + 1).padStart(2, '0'), String(date.getDate()).padStart(2, '0')].join('-');
}

function formatShortDate(dateStr) {
    return new Date(dateStr).toLocaleDateString('en-US', { month: 'short', day: 'numeric', year: 'numeric' });
}

function showCalendarMessage(message, type) {
    const box = document.getElementById('calendarMessage');
    box.textContent = message;
    box.className = `message ${type}`;
    box.classList.remove('hidden');
    if (type !== 'success') {
        setTimeout(() => box.classList.add('hidden'), 5000);
    }
}

function displayUserName(name) {
    const userNameSpan = document.getElementById('userName');
    if (userNameSpan && name) userNameSpan.textContent = name;
}

function displayCyclePhase(phaseData) {
    if (!phaseData) return;

    const icons = {
        Menstrual: 'Menstrual',
        Follicular: 'Follicular',
        Ovulation: 'Ovulation',
        Luteal: 'Luteal'
    };

    document.getElementById('phaseIcon').textContent = icons[phaseData.phase] || 'Cycle';
    document.getElementById('currentPhase').textContent = `${phaseData.phase} Phase`;
    document.getElementById('phaseDescription').textContent = phaseData.description;
}

function displayPrediction(predictionData, summary) {
    if (!predictionData) return;

    const badge = document.getElementById('predictionBadge');
    badge.textContent = predictionData.result;
    badge.className = 'prediction-badge';

    if (predictionData.result === 'Regular') {
        badge.classList.add('regular');
    } else if (predictionData.result === 'Mildly Irregular') {
        badge.classList.add('mildly-irregular');
    } else if (predictionData.result === 'Highly Irregular') {
        badge.classList.add('highly-irregular');
    }

    document.getElementById('predictionExplanation').textContent = predictionData.explanation;

    const details = document.getElementById('predictionDetails');
    if (!summary) {
        details.classList.add('hidden');
        return;
    }

    details.classList.remove('hidden');
    document.getElementById('predictionBadge').textContent = summary.status_text || predictionData.result;
    document.getElementById('stabilityScore').textContent = summary.stability_score !== null && summary.stability_score !== undefined
        ? `${summary.stability_score}/100`
        : 'Unavailable';
    document.getElementById('trustNote').textContent = summary.trust_note;

    const highlights = document.getElementById('predictionHighlights');
    highlights.innerHTML = '';
    (summary.highlights || []).forEach(item => {
        const li = document.createElement('li');
        li.textContent = item;
        highlights.appendChild(li);
    });
}

function displayNutrition(nutritionData) {
    const content = document.getElementById('nutritionContent');
    if (!nutritionData || !nutritionData.breakfast) {
        content.innerHTML = '<p>Complete cycle and lifestyle forms to get recommendations.</p>';
        return;
    }

    function renderList(title, items) {
        const safeItems = Array.isArray(items) ? items : [];
        let html = `<section class="meal-block"><h4>${title}</h4><ul class="nutrition-list">`;
        safeItems.forEach(item => {
            html += typeof item === 'string' ? `<li>${item}</li>` : `<li><strong>${item.name}</strong> - ${item.reason}</li>`;
        });
        html += '</ul></section>';
        return html;
    }

    content.innerHTML = [
        renderList('Breakfast', nutritionData.breakfast),
        renderList('Lunch', nutritionData.lunch),
        renderList('Dinner', nutritionData.dinner),
        renderList('Snacks', nutritionData.snacks)
    ].join('');
}

function displayCravings(cravings, alternatives) {
    const card = document.getElementById('cravingsCard');
    if (!cravings || cravings.trim() === '') {
        card.style.display = 'none';
        return;
    }

    card.style.display = 'block';
    document.getElementById('userCraving').textContent = cravings;

    const content = document.getElementById('alternativesContent');
    if (alternatives && alternatives.length > 0) {
        content.innerHTML = `<ul class="alternatives-list">${alternatives.map(alt => `<li>${alt}</li>`).join('')}</ul>`;
    } else {
        content.innerHTML = '<p>No alternatives available right now.</p>';
    }
}

function populateOverview(phaseData, summary) {
    const phaseTitle = document.getElementById('overviewPhase');
    const phaseNote = document.getElementById('overviewPhaseNote');
    const nextPeriod = document.getElementById('overviewNextPeriod');
    const nextPeriodNote = document.getElementById('overviewNextPeriodNote');
    const status = document.getElementById('overviewStatus');
    const statusNote = document.getElementById('overviewStatusNote');
    const score = document.getElementById('overviewScore');
    const scoreNote = document.getElementById('overviewScoreNote');

    phaseTitle.textContent = phaseData ? `${phaseData.phase} Phase` : 'Pending';
    phaseNote.textContent = phaseData ? phaseData.description : 'Add data to see this.';

    if (predictedPeriod && predictedPeriod.predicted_date) {
        const predictedDate = new Date(predictedPeriod.predicted_date);
        const today = new Date();
        const daysUntil = Math.ceil((predictedDate - today) / (1000 * 60 * 60 * 24));
        nextPeriod.textContent = formatShortDate(predictedPeriod.predicted_date);
        if (daysUntil > 0) {
            nextPeriodNote.textContent = `Expected in about ${daysUntil} day${daysUntil === 1 ? '' : 's'}.`;
        } else if (daysUntil === 0) {
            nextPeriodNote.textContent = 'Expected today based on the current cycle estimate.';
        } else {
            nextPeriodNote.textContent = 'Prediction is based on your last recorded cycle.';
        }
    } else {
        nextPeriod.textContent = 'Not ready';
        nextPeriodNote.textContent = 'Add cycle data to see this.';
    }

    status.textContent = summary && summary.status_text ? summary.status_text : 'Pending';
    statusNote.textContent = summary && summary.trust_note
        ? summary.trust_note
        : 'Your irregularity pattern will appear after all forms are completed.';

    if (summary && summary.stability_score !== null && summary.stability_score !== undefined) {
        score.textContent = `${summary.stability_score}/100`;
        scoreNote.textContent = summary.stability_score >= 75
            ? 'Your latest cycle data looks comparatively steady.'
            : summary.stability_score >= 45
                ? 'Some variation is present in your latest entries.'
                : 'Your latest entries show stronger variation.';
    } else {
        score.textContent = 'Pending';
        scoreNote.textContent = 'Shown after analysis.';
    }
}


