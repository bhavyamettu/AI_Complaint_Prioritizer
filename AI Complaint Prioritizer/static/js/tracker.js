/**
 * AI Complaint Prioritizer - Complaint Tracking Page Controller
 */

document.addEventListener('DOMContentLoaded', () => {
  // Star rating selector for citizen feedback
  const stars = document.querySelectorAll('.star-rating-btn');
  const ratingInput = document.getElementById('feedback_rating_input');

  if (stars && ratingInput) {
    stars.forEach((btn) => {
      btn.addEventListener('click', (e) => {
        e.preventDefault();
        const val = parseInt(btn.getAttribute('data-value'), 10) || 5;
        ratingInput.value = val;
        stars.forEach((s) => {
          const sVal = parseInt(s.getAttribute('data-value'), 10) || 1;
          s.style.color = sVal <= val ? '#facc15' : '#475569';
        });
      });
    });
  }
});
