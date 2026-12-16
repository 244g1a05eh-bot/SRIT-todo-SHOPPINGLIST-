(() => {
  const sidebar = document.getElementById('sidebar');
  const mobileScrim = document.getElementById('mobile-scrim');
  const itemDialog = document.querySelector('[data-item-dialog]');
  const budgetDialog = document.querySelector('[data-budget-dialog]');
  const itemForm = document.getElementById('item-form');
  const nameInput = document.getElementById('id_name');
  const quantityInput = document.getElementById('id_quantity');
  const categoryInput = document.getElementById('id_category');
  const priceInput = document.getElementById('id_price');

  function showDialog(dialog) {
    if (!dialog) return;
    dialog.classList.add('is-open');
    document.body.style.overflow = 'hidden';
    const firstInput = dialog.querySelector('input:not([type="hidden"]), select');
    if (firstInput) firstInput.focus();
  }

  function hideDialog(dialog) {
    if (!dialog) return;
    dialog.classList.remove('is-open');
    if (!document.querySelector('.dialog-backdrop.is-open')) {
      document.body.style.overflow = '';
    }
  }

  document.querySelectorAll('[data-open-item]').forEach((button) => {
    button.addEventListener('click', () => {
      const isEdit = Boolean(button.dataset.itemAction);
      if (isEdit) {
        itemForm.action = button.dataset.itemAction;
        nameInput.value = button.dataset.itemName;
        quantityInput.value = button.dataset.itemQuantity;
        categoryInput.value = button.dataset.itemCategory;
        priceInput.value = button.dataset.itemPrice;
        document.getElementById('item-dialog-title').textContent = 'Edit item';
        itemForm.querySelector('[type="submit"]').textContent = 'Save changes';
      } else {
        itemForm.action = itemForm.dataset.createAction;
        itemForm.reset();
        const groceries = Array.from(categoryInput.options).find(
          (option) => option.textContent.trim() === 'Groceries',
        );
        if (groceries) categoryInput.value = groceries.value;
        document.getElementById('item-dialog-title').textContent = 'Add an item';
        itemForm.querySelector('[type="submit"]').textContent = 'Add to list';
      }
      showDialog(itemDialog);
    });
  });

  document.querySelectorAll('[data-open-budget]').forEach((button) => {
    button.addEventListener('click', () => showDialog(budgetDialog));
  });

  document.querySelectorAll('[data-dialog-close]').forEach((button) => {
    button.addEventListener('click', () => hideDialog(itemDialog));
  });

  document.querySelectorAll('[data-budget-close]').forEach((button) => {
    button.addEventListener('click', () => hideDialog(budgetDialog));
  });

  document.querySelectorAll('.dialog-backdrop').forEach((dialog) => {
    dialog.addEventListener('mousedown', (event) => {
      if (event.target === dialog) hideDialog(dialog);
    });
  });

  document.addEventListener('keydown', (event) => {
    if (event.key === 'Escape') {
      hideDialog(itemDialog);
      hideDialog(budgetDialog);
      closeMenu();
    }
  });

  function closeMenu() {
    if (sidebar) sidebar.classList.remove('sidebar-open');
    if (mobileScrim) mobileScrim.classList.remove('is-visible');
  }

  document.querySelectorAll('[data-menu-open]').forEach((button) => {
    button.addEventListener('click', () => {
      sidebar.classList.add('sidebar-open');
      mobileScrim.classList.add('is-visible');
    });
  });
  document.querySelectorAll('[data-menu-close]').forEach((button) => {
    button.addEventListener('click', closeMenu);
  });

  document.querySelectorAll('[data-auto-submit]').forEach((select) => {
    select.addEventListener('change', () => select.form.submit());
  });

  document.querySelectorAll('form[data-confirm]').forEach((form) => {
    form.addEventListener('submit', (event) => {
      if (!window.confirm(form.dataset.confirm)) event.preventDefault();
    });
  });

  function showToast(message) {
    const stack = document.getElementById('client-toast-stack');
    const toast = document.createElement('div');
    const check = document.createElement('span');
    toast.className = 'toast';
    check.className = 'toast-check';
    check.textContent = '✓';
    toast.append(check, document.createTextNode(message));
    stack.append(toast);
    window.setTimeout(() => toast.remove(), 3000);
  }

  document.querySelectorAll('[data-toast]').forEach((button) => {
    button.addEventListener('click', () => showToast(button.dataset.toast));
  });

  document.querySelectorAll('.toast-stack .toast').forEach((toast) => {
    window.setTimeout(() => toast.remove(), 3500);
  });

  if (itemDialog && itemDialog.classList.contains('is-open')) {
    const submitButton = itemForm.querySelector('[type="submit"]');
    const title = document.getElementById('item-dialog-title');
    const isEdit = title.textContent.trim() === 'Edit item';
    submitButton.textContent = isEdit ? 'Save changes' : 'Add to list';
    showDialog(itemDialog);
  }
})();
