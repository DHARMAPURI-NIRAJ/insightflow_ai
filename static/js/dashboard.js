/* InsightFlow AI – Dashboard JS */

document.addEventListener('DOMContentLoaded', () => {
  renderCharts();
  feather.replace();
});

// ── Chart rendering ──────────────────────────────────────────────────────────
function renderCharts() {
  const dataEl = document.getElementById('chartData');
  if (!dataEl) return;

  const data = JSON.parse(dataEl.textContent);

  renderSentimentChart(data.sentiment);
  renderRatingChart(data.ratings);
  renderEmotionChart(data.emotions);
  renderTrendChart(data.trend);
}

function chartDefaults() {
  return {
    responsive: true,
    maintainAspectRatio: false,
    plugins: {
      legend: {
        labels: {
          color: getComputedStyle(document.documentElement).getPropertyValue('--text-secondary').trim(),
          font: { family: 'DM Sans', size: 12 }
        }
      }
    }
  };
}

function renderSentimentChart(sentiment) {
  const ctx = document.getElementById('sentimentChart');
  if (!ctx) return;

  new Chart(ctx, {
    type: 'doughnut',
    data: {
      labels: ['Positive', 'Negative', 'Neutral'],
      datasets: [{
        data: [sentiment.positive, sentiment.negative, sentiment.neutral],
        backgroundColor: ['#22c55e', '#ef4444', '#94a3b8'],
        borderColor: 'transparent',
        borderWidth: 0,
        hoverOffset: 8
      }]
    },
    options: {
      ...chartDefaults(),
      cutout: '68%',
      plugins: {
        ...chartDefaults().plugins,
        tooltip: {
          callbacks: {
            label: ctx => ` ${ctx.label}: ${ctx.parsed}%`
          }
        }
      }
    }
  });
}

function renderRatingChart(ratings) {
  const ctx = document.getElementById('ratingChart');
  if (!ctx) return;

  const labels = ['1★', '2★', '3★', '4★', '5★'];
  const values = labels.map((_, i) => ratings[String(i + 1)] || 0);

  new Chart(ctx, {
    type: 'bar',
    data: {
      labels,
      datasets: [{
        label: 'Reviews',
        data: values,
        backgroundColor: [
          '#ef4444', '#f97316', '#eab308', '#84cc16', '#22c55e'
        ],
        borderRadius: 6,
        borderSkipped: false
      }]
    },
    options: {
      ...chartDefaults(),
      scales: {
        x: { grid: { display: false }, ticks: { color: '#94a3b8' } },
        y: { grid: { color: 'rgba(148,163,184,0.1)' }, ticks: { color: '#94a3b8', stepSize: 1 } }
      },
      plugins: { ...chartDefaults().plugins, legend: { display: false } }
    }
  });
}

function renderEmotionChart(emotions) {
  const ctx = document.getElementById('emotionChart');
  if (!ctx) return;

  if (!emotions || Object.keys(emotions).length === 0) {
    ctx.parentElement.innerHTML = '<div class="no-chart-data">No emotion data yet</div>';
    return;
  }

  const emotionColors = {
    joy: '#fbbf24', anger: '#ef4444', sadness: '#6366f1',
    fear: '#8b5cf6', surprise: '#06b6d4', disgust: '#f97316',
    neutral: '#94a3b8'
  };

  const labels = Object.keys(emotions);
  const values = Object.values(emotions);
  const colors = labels.map(l => emotionColors[l.toLowerCase()] || '#94a3b8');

  new Chart(ctx, {
    type: 'polarArea',
    data: {
      labels: labels.map(l => l.charAt(0).toUpperCase() + l.slice(1)),
      datasets: [{
        data: values,
        backgroundColor: colors.map(c => c + 'cc'),
        borderColor: colors,
        borderWidth: 1.5
      }]
    },
    options: {
      ...chartDefaults(),
      scales: {
        r: {
          grid: { color: 'rgba(148,163,184,0.15)' },
          ticks: { display: false }
        }
      }
    }
  });
}

function renderTrendChart(trend) {
  const ctx = document.getElementById('trendChart');
  if (!ctx) return;

  if (!trend || trend.length === 0) {
    ctx.parentElement.innerHTML = '<div class="no-chart-data">No trend data yet</div>';
    return;
  }

  const labels = trend.map(t => t.month);
  const values = trend.map(t => t.count);

  new Chart(ctx, {
    type: 'line',
    data: {
      labels,
      datasets: [{
        label: 'Reviews',
        data: values,
        borderColor: '#6366f1',
        backgroundColor: 'rgba(99,102,241,0.08)',
        borderWidth: 2.5,
        pointBackgroundColor: '#6366f1',
        pointRadius: 4,
        pointHoverRadius: 6,
        tension: 0.4,
        fill: true
      }]
    },
    options: {
      ...chartDefaults(),
      scales: {
        x: { grid: { display: false }, ticks: { color: '#94a3b8' } },
        y: {
          grid: { color: 'rgba(148,163,184,0.1)' },
          ticks: { color: '#94a3b8', stepSize: 1 },
          beginAtZero: true
        }
      },
      plugins: { ...chartDefaults().plugins, legend: { display: false } }
    }
  });
}

// ── Full pipeline trigger ────────────────────────────────────────────────────
async function runFullPipeline() {
  const btn = document.getElementById('generateBtn');
  const btnText = document.getElementById('generateBtnText');
  const modal = document.getElementById('pipelineModal');
  const log = document.getElementById('pipelineLog');

  btn.disabled = true;
  btnText.textContent = 'Running…';
  modal.style.display = 'flex';
  log.innerHTML = '';

  function addLog(msg) {
    const div = document.createElement('div');
    div.className = 'log-entry';
    div.textContent = msg;
    log.appendChild(div);
    log.scrollTop = log.scrollHeight;
  }

  addLog('🚀 Starting InsightFlow AI pipeline…');

  try {
    const resp = await fetch('/api/full-pipeline', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' }
    });
    const data = await resp.json();

    if (data.steps) {
      for (const step of data.steps) {
        await delay(300);
        addLog(step);
      }
    }

    if (data.success) {
      addLog('✨ Done! Refreshing dashboard…');
      await delay(1500);
      window.location.reload();
    } else {
      addLog('❌ Error: ' + (data.error || 'Unknown error'));
      await delay(2000);
      closeModal();
    }
  } catch (err) {
    addLog('❌ Network error: ' + err.message);
    await delay(2000);
    closeModal();
  }
}

function closeModal() {
  document.getElementById('pipelineModal').style.display = 'none';
  const btn = document.getElementById('generateBtn');
  if (btn) {
    btn.disabled = false;
    document.getElementById('generateBtnText').textContent = 'Generate Business Insights';
  }
}

function delay(ms) {
  return new Promise(resolve => setTimeout(resolve, ms));
}
