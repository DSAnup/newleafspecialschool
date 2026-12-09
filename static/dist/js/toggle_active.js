// static/dist/js/toggle_active.js

(function () {
  const modal    = document.getElementById('toggleActiveModal');
  const titleEl  = document.getElementById('toggleActiveTitle');
  const bodyEl   = document.getElementById('toggleActiveBody');
  const confirmBtn = document.getElementById('toggleActiveConfirm');

  if (!modal) return;   // guard: only run if modal is in the DOM

  let pending = null;   // { btn, appLabel, modelName, pk, isActive }

  // Open modal when any toggle button is clicked
  document.addEventListener('click', function (e) {
    const btn = e.target.closest('[data-toggle-active]');
    if (!btn) return;

    const isActive   = btn.dataset.isActive === 'true';
    const objectName = btn.dataset.objectName || 'this record';
    const action     = isActive ? 'deactivate' : 'activate';

    pending = {
      btn,
      appLabel:  btn.dataset.appLabel,
      modelName: btn.dataset.modelName,
      pk:        btn.dataset.pk,
      isActive,
    };

    titleEl.textContent = (isActive ? 'Deactivate' : 'Activate') + ' — ' + objectName;
    bodyEl.textContent  = 'Are you sure you want to ' + action + ' "' + objectName + '"?';
    confirmBtn.className = 'btn ' + (isActive ? 'btn-danger' : 'btn-success');
    confirmBtn.textContent = isActive ? 'Yes, Deactivate' : 'Yes, Activate';

    const bsModal = bootstrap.Modal.getOrCreateInstance(modal);
    bsModal.show();
  });

  // Confirm button — fire AJAX
  confirmBtn.addEventListener('click', function () {
    if (!pending) return;
    const { btn, appLabel, modelName, pk, isActive } = pending;

    confirmBtn.disabled = true;
    confirmBtn.textContent = 'Saving…';

    const csrf = document.cookie.match(/csrftoken=([^;]+)/)?.[1] || '';

    fetch('/toggle-active/', {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
        'X-CSRFToken': csrf,
      },
      body: JSON.stringify({ app_label: appLabel, model_name: modelName, pk }),
    })
      .then(r => r.json())
      .then(data => {
        if (data.error) { alert(data.error); return; }

        // Update the button's own data attribute
        btn.dataset.isActive = String(data.is_active);

        // Swap the badge in the same row / card
        const row   = btn.closest('tr, .card, [data-active-row]');
        const badge = row?.querySelector('[data-active-badge]');
        if (badge) {
          badge.textContent = data.label;
          badge.className   = data.is_active
            ? 'badge bg-success-lt text-success'
            : 'badge bg-danger-lt text-danger';
        }

        // Optionally swap button icon/title
        btn.title = data.is_active ? 'Deactivate' : 'Activate';

        bootstrap.Modal.getInstance(modal).hide();
        pending = null;
      })
      .catch(() => alert('Network error. Please try again.'))
      .finally(() => {
        confirmBtn.disabled    = false;
        confirmBtn.textContent = 'Confirm';
      });
  });
})();