/**
 * AI Complaint Prioritizer - Department Dashboard Controller
 */

function switchView(viewType) {
  const tableView = document.getElementById('table-view-section');
  const kanbanView = document.getElementById('kanban-view-section');
  const btnTable = document.getElementById('btn-view-table');
  const btnKanban = document.getElementById('btn-view-kanban');

  if (viewType === 'kanban') {
    if (tableView) tableView.style.display = 'none';
    if (kanbanView) kanbanView.style.display = 'grid';
    if (btnKanban) btnKanban.classList.add('active');
    if (btnTable) btnTable.classList.remove('active');
  } else {
    if (tableView) tableView.style.display = 'block';
    if (kanbanView) kanbanView.style.display = 'none';
    if (btnTable) btnTable.classList.add('active');
    if (btnKanban) btnKanban.classList.remove('active');
  }
}

function openStatusModal(complaintId, currentStatus, currentWorker) {
  const modal = document.getElementById('status-update-modal');
  const idDisplay = document.getElementById('modal-complaint-id-text');
  const form = document.getElementById('status-update-form');
  const statusSelect = document.getElementById('modal-status-select');
  const workerInput = document.getElementById('modal-worker-input');

  if (idDisplay) idDisplay.textContent = complaintId;
  if (form) form.action = '/department/complaint/' + complaintId + '/update-status';
  if (statusSelect && currentStatus) statusSelect.value = currentStatus;
  if (workerInput) workerInput.value = currentWorker || '';

  openModal('status-update-modal');
}

document.addEventListener('DOMContentLoaded', () => {
  // Attach event listener for update modal buttons
  document.querySelectorAll('.btn-update-modal').forEach((btn) => {
    btn.addEventListener('click', (e) => {
      e.preventDefault();
      const id = btn.getAttribute('data-id');
      const status = btn.getAttribute('data-status');
      const worker = btn.getAttribute('data-worker') || '';
      openStatusModal(id, status, worker);
    });
  });

  // Table vs Kanban switcher
  const btnTable = document.getElementById('btn-view-table');
  const btnKanban = document.getElementById('btn-view-kanban');
  if (btnTable) {
    btnTable.addEventListener('click', () => switchView('table'));
  }
  if (btnKanban) {
    btnKanban.addEventListener('click', () => switchView('kanban'));
  }

  // Modal close buttons
  document.querySelectorAll('[data-close-modal]').forEach((btn) => {
    btn.addEventListener('click', () => {
      const modalId = btn.getAttribute('data-close-modal');
      closeModal(modalId);
    });
  });
});
