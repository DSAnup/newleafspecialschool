document.addEventListener('DOMContentLoaded', function() {
    const quickEditModal = new bootstrap.Modal(document.getElementById('quickEditModal'));
    const quickEditBody = document.getElementById('quickEditBody');
    let currentEditUrl = ''; // Store the URL for the current record being edited

    // 1. Open Modal and Load Form
    // Event delegation: the table body is replaced by AJAX search/filter,
    // so bound listeners are lost — listen on the document instead.
    document.addEventListener('click', function(e) {
        const btn = e.target.closest('.quick-edit-btn');
        if (!btn) return;

        const url = btn.dataset.url;
        currentEditUrl = url; // <--- SAVE THE URL HERE

        quickEditBody.innerHTML = '<div class="text-center py-5"><div class="spinner-border text-primary" role="status"></div><p class="mt-2">Loading form...</p></div>';
        quickEditModal.show();

        fetch(url, {
            headers: { 'X-Requested-With': 'XMLHttpRequest' }
        })
        .then(response => {
            if (!response.ok) throw new Error('Network response was not ok');
            return response.text();
        })
        .then(html => {
            quickEditBody.innerHTML = html;
            initCustomSearchSelect(quickEditBody);
            setupFormSubmission();
        })
        .catch(err => {
            console.error(err);
            quickEditBody.innerHTML = '<div class="alert alert-danger">Error loading form. Please check your permissions.</div>';
        });
    });

    // 2. Initialize custom searchable dropdowns (no library needed)
    function initCustomSearchSelect(container) {
        container.querySelectorAll('select[id^="select-states"]').forEach(function(select) {
            if (select.dataset.searchEnhanced) return;
            select.dataset.searchEnhanced = '1';

            select.style.display = 'none';

            var wrapper = document.createElement('div');
            wrapper.className = 'position-relative';
            select.parentNode.insertBefore(wrapper, select);
            wrapper.appendChild(select);

            var display = document.createElement('div');
            display.className = 'form-control';
            display.tabIndex = 0;
            display.style.cssText = 'cursor:pointer;display:flex;align-items:center;justify-content:space-between;min-height:38px;background:#fff;';
            display.innerHTML = '<span class="cs-text" style="flex:1;overflow:hidden;text-overflow:ellipsis;white-space:nowrap;">' + (select.options[select.selectedIndex] ? select.options[select.selectedIndex].text : '') + '</span><span style="margin-left:6px;opacity:.6;flex-shrink:0;">&#9660;</span>';
            wrapper.appendChild(display);

            var panel = document.createElement('div');
            panel.className = 'cs-panel';
            panel.style.cssText = 'display:none;position:absolute;top:100%;left:0;right:0;z-index:9999;background:#fff;border:1px solid #d9dfe5;border-radius:6px;box-shadow:0 8px 24px rgba(0,0,0,.12);margin-top:2px;overflow:hidden;';
            wrapper.appendChild(panel);

            var search = document.createElement('input');
            search.type = 'text';
            search.placeholder = 'Search...';
            search.className = 'form-control';
            search.style.cssText = 'border:0;border-bottom:1px solid #eef2f6;border-radius:0;padding:10px 12px;outline:none;box-shadow:none;font-size:14px;';
            panel.appendChild(search);

            var list = document.createElement('div');
            list.style.cssText = 'max-height:200px;overflow-y:auto;';
            panel.appendChild(list);

            function renderOptions(filter) {
                list.innerHTML = '';
                var q = (filter || '').toLowerCase().trim();
                var shown = 0;

                for (var j = 0; j < select.options.length; j++) {
                    var opt = select.options[j];
                    var text = opt.text || '';
                    if (q && text.toLowerCase().indexOf(q) === -1 && opt.value) continue;

                    shown++;
                    var item = document.createElement('div');
                    item.textContent = text;
                    item.style.cssText = 'padding:8px 12px;cursor:pointer;font-size:14px;';
                    if (!opt.value) {
                        item.style.color = '#999';
                        item.style.cursor = 'default';
                    } else if (opt.selected) {
                        item.style.background = '#eef2f6';
                        item.style.fontWeight = '500';
                    }

                    item.addEventListener('mouseenter', function() {
                        if (this.dataset.val !== '') this.style.background = '#f5f8fc';
                    });
                    item.addEventListener('mouseleave', function() {
                        this.style.background = this.dataset.sel === '1' ? '#eef2f6' : '';
                    });

                    (function(optVal, optText, isPlaceholder) {
                        item.addEventListener('click', function() {
                            if (isPlaceholder) return;
                            select.value = optVal;
                            display.querySelector('.cs-text').textContent = optText;
                            panel.style.display = 'none';
                            select.dispatchEvent(new Event('change', {bubbles: true}));
                        });
                    })(opt.value, text, !opt.value);

                    item.dataset.val = opt.value || '';
                    item.dataset.sel = opt.selected ? '1' : '0';
                    list.appendChild(item);
                }

                if (!shown) {
                    var empty = document.createElement('div');
                    empty.textContent = 'No results';
                    empty.style.cssText = 'padding:12px;color:#999;text-align:center;font-size:13px;';
                    list.appendChild(empty);
                }
            }

            renderOptions('');

            function openPanel() { panel.style.display = 'block'; search.value = ''; renderOptions(''); search.focus(); }
            function closePanel() { panel.style.display = 'none'; }

            display.addEventListener('click', function(e) {
                e.stopPropagation();
                if (panel.style.display === 'block') closePanel(); else openPanel();
            });

            search.addEventListener('input', function() { renderOptions(this.value); });
            search.addEventListener('keydown', function(e) { if (e.key === 'Escape') closePanel(); });

            document.addEventListener('click', function(e) {
                if (!wrapper.contains(e.target)) closePanel();
            });
        });
    }

    // 3. Handle Form Submission
    function setupFormSubmission() {
        const form = document.getElementById('ajax-edit-form');
        if (!form) return;

        form.addEventListener('submit', function(e) {
            e.preventDefault();
            
            const submitBtn = form.querySelector('button[type="submit"]');
            const originalBtnText = submitBtn.innerText;
            
            submitBtn.disabled = true;
            submitBtn.innerText = 'Saving...';

            const formData = new FormData(form);
            
            // USE currentEditUrl INSTEAD OF window.location.href
            fetch(currentEditUrl, { 
                method: 'POST',
                body: formData,
                headers: { 
                    'X-Requested-With': 'XMLHttpRequest',
                    // Note: CSRF token is already inside the FormData from the {% csrf_token %} in template
                }
            })
            .then(async response => {
                const data = await response.json();
                if (data.status === 'success') {
                    // 1. Update the toast message with the text from Django
                    document.getElementById('toastMessage').innerText = data.message;
                    
                    // 2. Show the Bootstrap Toast
                    const toastEl = document.getElementById('successToast');
                    const toast = new bootstrap.Toast(toastEl);
                    toast.show();

                    // 3. Close the modal
                    const modalEl = document.getElementById('quickEditModal');
                    const modal = bootstrap.Modal.getInstance(modalEl);
                    modal.hide();

                    // 4. Delay the reload so the user can actually see the success message
                    setTimeout(() => {
                        location.reload(); 
                    }, 1500); // 1.5 second delay
                } else {
                    alert('Error: ' + (data.message || 'Validation failed'));
                    submitBtn.disabled = false;
                    submitBtn.innerText = originalBtnText;
                }
            }).catch(err => {
                console.error(err);
                alert('An unexpected error occurred while saving.');
                submitBtn.disabled = false;
                submitBtn.innerText = originalBtnText;
            });
        });
    }
});
