/**
 * AI Complaint Prioritizer - Community Analytics Dashboard Charts & Map
 */

function initCommunityCharts(statsData) {
  if (typeof Chart === 'undefined' || !statsData) return;

  // 1. Category Distribution Chart (Doughnut)
  const catCanvas = document.getElementById('categoryDistributionChart');
  if (catCanvas && statsData.category_breakdown) {
    const labels = statsData.category_breakdown.map(c => c.category);
    const dataVals = statsData.category_breakdown.map(c => c.count);

    new Chart(catCanvas, {
      type: 'doughnut',
      data: {
        labels: labels,
        datasets: [{
          data: dataVals,
          backgroundColor: [
            '#ef4444', '#f97316', '#eab308', '#10b981', '#06b6d4',
            '#3b82f6', '#8b5cf6', '#ec4899', '#14b8a6', '#f43f5e'
          ],
          borderWidth: 2,
          borderColor: '#111827'
        }]
      },
      options: {
        responsive: true,
        maintainAspectRatio: false,
        plugins: {
          legend: {
            position: 'right',
            labels: { color: '#94a3b8', boxWidth: 12, font: { family: 'Inter', size: 12 } }
          }
        },
        cutout: '68%'
      }
    });
  }

  // 2. Priority Breakdown Chart (Bar)
  const priorityCanvas = document.getElementById('priorityBreakdownChart');
  if (priorityCanvas) {
    new Chart(priorityCanvas, {
      type: 'bar',
      data: {
        labels: ['Critical', 'High', 'Medium', 'Low'],
        datasets: [{
          label: 'Complaints',
          data: [statsData.critical || 0, statsData.high || 0, statsData.medium || 0, statsData.low || 0],
          backgroundColor: ['#ef4444', '#f97316', '#eab308', '#10b981'],
          borderRadius: 6
        }]
      },
      options: {
        responsive: true,
        maintainAspectRatio: false,
        plugins: {
          legend: { display: false }
        },
        scales: {
          x: { grid: { display: false }, ticks: { color: '#94a3b8' } },
          y: { grid: { color: 'rgba(255,255,255,0.05)' }, ticks: { color: '#94a3b8', stepSize: 1 } }
        }
      }
    });
  }
}

function initCommunityMap(mapComplaints) {
  const container = document.getElementById('community-map-container');
  if (!container || typeof L === 'undefined' || !mapComplaints) return;

  if (container._leaflet_id) {
    container._leaflet_id = null;
  }

  const map = L.map('community-map-container').setView([19.0760, 72.8777], 12);

  L.tileLayer('https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png', {
    attribution: '© OpenStreetMap contributors'
  }).addTo(map);

  const priorityColors = {
    'Critical': '#ef4444',
    'High': '#f97316',
    'Medium': '#eab308',
    'Low': '#10b981'
  };

  mapComplaints.forEach((c) => {
    if (c.latitude && c.longitude) {
      const color = priorityColors[c.priority] || '#3b82f6';
      const circle = L.circleMarker([c.latitude, c.longitude], {
        radius: c.priority === 'Critical' ? 10 : 7,
        fillColor: color,
        color: '#ffffff',
        weight: 1.5,
        opacity: 1,
        fillOpacity: 0.85
      }).addTo(map);

      circle.bindPopup(`
        <div style="font-family: 'Inter', sans-serif; font-size: 12px; color: #1e293b;">
          <strong>${c.complaint_id}</strong><br>
          <b>${c.title}</b><br>
          <span style="color: ${color}; font-weight: bold;">[${c.priority} Priority]</span> - ${c.category}<br>
          <small>Status: ${c.status}</small><br>
          <a href="/track/${c.complaint_id}" style="color: #2563eb; text-decoration: underline; font-weight: 600; display: inline-block; margin-top: 4px;">Track Issue →</a>
        </div>
      `);
    }
  });
}
