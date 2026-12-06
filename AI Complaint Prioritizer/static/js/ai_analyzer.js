/**
 * AI Complaint Prioritizer - Live AI Analysis Engine Preview
 */

let debounceTimer = null;

function triggerLiveAIAnalysis(customText = null) {
  clearTimeout(debounceTimer);
  debounceTimer = setTimeout(() => {
    runAIAnalysis(customText);
  }, 350);
}

async function runAIAnalysis(overrideText = null) {
  const descEl = document.getElementById('description_input');
  const addressEl = document.getElementById('address_input');
  const emergencyEl = document.getElementById('is_emergency_input');

  const text = overrideText || (descEl ? descEl.value : '');
  const address = addressEl ? addressEl.value : '';
  const isEmergency = emergencyEl ? (emergencyEl.value === '1' || emergencyEl.checked === true) : false;

  const aiCategoryEl = document.getElementById('ai-predicted-category');
  const aiDeptEl = document.getElementById('ai-predicted-dept');
  const aiPriorityEl = document.getElementById('ai-predicted-priority');
  const aiSlaEl = document.getElementById('ai-predicted-sla');
  const aiConfidenceFill = document.getElementById('ai-confidence-fill');
  const aiConfidenceVal = document.getElementById('ai-confidence-val');
  const aiReasoningEl = document.getElementById('ai-reasoning-text');

  if (!text || text.trim().length < 4) {
    if (aiCategoryEl) aiCategoryEl.textContent = 'Auto-detecting...';
    if (aiDeptEl) aiDeptEl.textContent = 'Auto-routing...';
    if (aiPriorityEl) {
      aiPriorityEl.textContent = 'Medium';
      aiPriorityEl.className = 'badge badge-medium';
    }
    if (aiReasoningEl) aiReasoningEl.textContent = 'Type your complaint or use voice input to see real-time AI categorization, department prediction, and priority analysis.';
    return;
  }

  try {
    const res = await fetch('/api/ai/analyze', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ text, address, is_emergency: isEmergency })
    });

    if (!res.ok) return;
    const data = await res.json();

    if (aiCategoryEl) aiCategoryEl.textContent = data.category;
    if (aiDeptEl) aiDeptEl.textContent = data.department_name;
    if (aiSlaEl) aiSlaEl.textContent = `${data.sla_hours} Hours`;

    if (aiPriorityEl) {
      aiPriorityEl.textContent = data.priority;
      aiPriorityEl.className = `badge badge-${data.priority.toLowerCase()}`;
    }

    if (aiConfidenceFill && aiConfidenceVal) {
      const pct = Math.round(data.confidence * 100);
      aiConfidenceFill.style.width = `${pct}%`;
      aiConfidenceVal.textContent = `${pct}%`;
    }

    if (aiReasoningEl) {
      aiReasoningEl.innerHTML = `<strong>AI Rationale:</strong> ${data.reasoning}`;
    }
  } catch (err) {
    console.error('Error during AI live analysis:', err);
  }
}

document.addEventListener('DOMContentLoaded', () => {
  const descEl = document.getElementById('description_input');
  const addressEl = document.getElementById('address_input');
  const emergencyEl = document.getElementById('is_emergency_input');

  if (descEl) {
    descEl.addEventListener('input', () => triggerLiveAIAnalysis());
  }
  if (addressEl) {
    addressEl.addEventListener('input', () => triggerLiveAIAnalysis());
  }
  if (emergencyEl) {
    emergencyEl.addEventListener('change', () => triggerLiveAIAnalysis());
  }

  // Initial trigger if values pre-exist
  if (descEl && descEl.value) {
    runAIAnalysis();
  }
});
