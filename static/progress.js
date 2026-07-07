let progressChartInstance = null;

function updateStatsAndChart() {
  fetch('/api/stats')
    .then(response => response.json())
    .then(data => {
      // Update global pomodoro text
      const globalTextEl = document.getElementById('global-pomodoros-text');
      if (globalTextEl) {
        globalTextEl.textContent = `🍅 ${data.total_pomodoros} focus sessions logged`;
      }

      const completed = data.completed || 0;
      const incomplete = data.incomplete || 0;
      
      // Update center percentage text
      const total = completed + incomplete;
      const percent = total > 0 ? Math.round((completed / total) * 100) : 0;
      const percentTextEl = document.getElementById('chart-percent');
      if (percentTextEl) {
        percentTextEl.textContent = `${percent}%`;
      }

      const ctx = document.getElementById('progressChart');
      if (!ctx) return;

      if (progressChartInstance) {
        // Update existing chart data
        progressChartInstance.data.datasets[0].data = [completed, incomplete];
        progressChartInstance.update();
      } else {
        // Create new chart
        const ctx2d = ctx.getContext('2d');
        progressChartInstance = new Chart(ctx2d, {
          type: 'doughnut',
          data: {
            labels: ['Completed', 'Incomplete'],
            datasets: [{
              data: [completed, incomplete],
              backgroundColor: ['#4B8F6C', '#D64545'],
              borderWidth: 1,
              borderColor: '#2B2B2B'
            }]
          },
          options: {
            cutout: '78%', /* Sleek thin layout */
            responsive: true,
            plugins: {
              legend: {
                labels: {
                  color: '#2B2B2B',
                  font: {
                    family: 'Pontano Sans',
                    size: 13
                  }
                }
              }
            }
          }
        });
      }
    })
    .catch(err => console.error('Error fetching stats:', err));
}

// Expose globally so index.html can trigger updates
window.updateStatsAndChart = updateStatsAndChart;

// Run on page load
document.addEventListener('DOMContentLoaded', () => {
  updateStatsAndChart();
});
