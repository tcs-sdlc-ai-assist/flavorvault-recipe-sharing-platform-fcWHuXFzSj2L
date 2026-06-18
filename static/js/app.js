/**
 * FlavorVault — Global client-side interactivity (vanilla JS, no frameworks).
 *
 * Loaded at the end of <body> in base.html.  Template-specific inline scripts
 * (recipe form, detail star-rating, profile tabs) run before this file, so we
 * must NOT re-bind listeners they already attach.  This module adds the
 * site-wide behaviours that every page may need.
 */
document.addEventListener('DOMContentLoaded', function () {

  /* ------------------------------------------------------------------ */
  /*  (a) MOBILE HAMBURGER MENU TOGGLE                                  */
  /* ------------------------------------------------------------------ */
  var hamburgerBtn = document.getElementById('hamburger-btn');
  var mobileMenu   = document.getElementById('mobile-menu');

  if (hamburgerBtn && mobileMenu) {
    hamburgerBtn.addEventListener('click', function () {
      mobileMenu.classList.toggle('hidden');
    });
  }

  /* ------------------------------------------------------------------ */
  /*  USER DROPDOWN TOGGLE (desktop)                                    */
  /* ------------------------------------------------------------------ */
  var userMenuBtn  = document.getElementById('user-menu-btn');
  var userDropdown = document.getElementById('user-dropdown');

  if (userMenuBtn && userDropdown) {
    userMenuBtn.addEventListener('click', function (e) {
      e.stopPropagation();
      userDropdown.classList.toggle('hidden');
    });

    // Close dropdown when clicking outside
    document.addEventListener('click', function (e) {
      if (!userDropdown.classList.contains('hidden')) {
        var container = document.getElementById('user-menu-container');
        if (container && !container.contains(e.target)) {
          userDropdown.classList.add('hidden');
        }
      }
    });
  }

  /* ------------------------------------------------------------------ */
  /*  (b) DYNAMIC INGREDIENT ROWS  — global helpers for inline onclick  */
  /* ------------------------------------------------------------------ */
  // The recipe form template (form.html) uses onclick="removeRow(this)" and
  // onclick="removeStepRow(this)".  Those inline scripts also define the
  // functions and attach add-button listeners.  We expose the same globals
  // here as a safety net so the onclick attributes always resolve, even if
  // the inline block is absent (e.g. on a page that only includes base.html).

  if (typeof window.removeRow === 'undefined') {
    window.removeRow = function (btn) {
      var container = document.getElementById('ingredients-container');
      if (container && container.querySelectorAll('.ingredient-row').length > 1) {
        btn.closest('.ingredient-row').remove();
      }
    };
  }

  /* ------------------------------------------------------------------ */
  /*  (c) DYNAMIC STEP ROWS — global helpers                            */
  /* ------------------------------------------------------------------ */
  if (typeof window.renumberSteps === 'undefined') {
    window.renumberSteps = function () {
      var rows = document.querySelectorAll('#steps-container .step-row');
      rows.forEach(function (row, idx) {
        var num = row.querySelector('.step-number');
        if (num) {
          num.textContent = idx + 1;
        }
      });
    };
  }

  if (typeof window.removeStepRow === 'undefined') {
    window.removeStepRow = function (btn) {
      var container = document.getElementById('steps-container');
      if (container && container.querySelectorAll('.step-row').length > 1) {
        btn.closest('.step-row').remove();
        window.renumberSteps();
      }
    };
  }

  // Attach add-ingredient / add-step listeners only when the inline script
  // has NOT already done so (detected by checking a data-flag we set).
  var addIngredientBtn = document.getElementById('add-ingredient-btn');
  if (addIngredientBtn && !addIngredientBtn.dataset.bound) {
    addIngredientBtn.dataset.bound = '1';
    addIngredientBtn.addEventListener('click', function () {
      var container = document.getElementById('ingredients-container');
      if (!container) return;
      var row = document.createElement('div');
      row.className = 'ingredient-row flex items-center gap-2';
      row.innerHTML =
        '<input type="text" name="ingredient_quantity[]" placeholder="Qty" class="w-20 px-3 py-2 border border-slate-300 rounded-lg focus:ring-2 focus:ring-orange-400 focus:border-orange-400 outline-none transition text-sm" />' +
        '<input type="text" name="ingredient_unit[]" placeholder="Unit" class="w-24 px-3 py-2 border border-slate-300 rounded-lg focus:ring-2 focus:ring-orange-400 focus:border-orange-400 outline-none transition text-sm" />' +
        '<input type="text" name="ingredient_name[]" placeholder="Ingredient name" required class="flex-1 px-3 py-2 border border-slate-300 rounded-lg focus:ring-2 focus:ring-orange-400 focus:border-orange-400 outline-none transition text-sm" />' +
        '<button type="button" onclick="removeRow(this)" class="p-2 text-slate-400 hover:text-red-500 transition" title="Remove ingredient">' +
          '<svg class="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M19 7l-.867 12.142A2 2 0 0116.138 21H7.862a2 2 0 01-1.995-1.858L5 7m5 4v6m4-6v6m1-10V4a1 1 0 00-1-1h-4a1 1 0 00-1 1v3M4 7h16"/></svg>' +
        '</button>';
      container.appendChild(row);
    });
  }

  var addStepBtn = document.getElementById('add-step-btn');
  if (addStepBtn && !addStepBtn.dataset.bound) {
    addStepBtn.dataset.bound = '1';
    addStepBtn.addEventListener('click', function () {
      var container = document.getElementById('steps-container');
      if (!container) return;
      var count = container.querySelectorAll('.step-row').length + 1;
      var row = document.createElement('div');
      row.className = 'step-row flex items-start gap-2';
      row.innerHTML =
        '<span class="step-number flex-shrink-0 w-8 h-8 bg-orange-500 text-white rounded-full flex items-center justify-center text-sm font-bold mt-2">' + count + '</span>' +
        '<textarea name="step_instruction[]" rows="2" required placeholder="Describe this step..." class="flex-1 px-3 py-2 border border-slate-300 rounded-lg focus:ring-2 focus:ring-orange-400 focus:border-orange-400 outline-none transition text-sm resize-none"></textarea>' +
        '<button type="button" onclick="removeStepRow(this)" class="p-2 text-slate-400 hover:text-red-500 transition mt-2" title="Remove step">' +
          '<svg class="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M19 7l-.867 12.142A2 2 0 0116.138 21H7.862a2 2 0 01-1.995-1.858L5 7m5 4v6m4-6v6m1-10V4a1 1 0 00-1-1h-4a1 1 0 00-1 1v3M4 7h16"/></svg>' +
        '</button>';
      container.appendChild(row);
    });
  }

  /* ------------------------------------------------------------------ */
  /*  (d) STAR RATING SELECTOR (review form)                            */
  /* ------------------------------------------------------------------ */
  // detail.html has its own inline script for star rating.  We add a
  // delegated version here that works on any page with #star-selector,
  // but only if the inline script hasn't already run (check data-flag).
  var starSelector = document.getElementById('star-selector');
  if (starSelector && !starSelector.dataset.bound) {
    starSelector.dataset.bound = '1';

    // Helper: update star colours up to a given value
    function paintStars(container, upTo) {
      var svgs = container.querySelectorAll('svg');
      svgs.forEach(function (svg, idx) {
        svg.classList.toggle('text-yellow-400', idx < upTo);
        svg.classList.toggle('text-slate-300', idx >= upTo);
      });
    }

    // Helper: get the currently-checked value
    function checkedValue(container) {
      var checked = container.querySelector('input:checked');
      return checked ? parseInt(checked.value, 10) : 0;
    }

    // Hover preview
    starSelector.addEventListener('mouseover', function (e) {
      var svg = e.target.closest('svg');
      if (!svg) return;
      var val = parseInt(svg.dataset.value || svg.parentElement.querySelector('input').value, 10);
      paintStars(starSelector, val);
    });

    // Restore on mouse leave
    starSelector.addEventListener('mouseleave', function () {
      paintStars(starSelector, checkedValue(starSelector));
    });

    // Click to select
    starSelector.addEventListener('click', function (e) {
      var label = e.target.closest('label');
      if (!label) return;
      var input = label.querySelector('input');
      if (input) {
        input.checked = true;
        paintStars(starSelector, parseInt(input.value, 10));
      }
    });
  }

  /* ------------------------------------------------------------------ */
  /*  (e) FLASH MESSAGE AUTO-DISMISS                                    */
  /* ------------------------------------------------------------------ */
  var flashMessage = document.getElementById('flash-message');
  if (flashMessage) {
    setTimeout(function () {
      flashMessage.style.transition = 'opacity 0.5s ease';
      flashMessage.style.opacity = '0';
      setTimeout(function () {
        if (flashMessage.parentNode) {
          flashMessage.parentNode.removeChild(flashMessage);
        }
      }, 500);
    }, 5000);
  }

  /* ------------------------------------------------------------------ */
  /*  (f) FAVORITE BUTTON TOGGLE (progressive enhancement via fetch)    */
  /* ------------------------------------------------------------------ */
  // Favorite forms POST to /recipes/{id}/favorite.  We intercept them to
  // avoid a full page reload.  The form still works without JS.
  document.querySelectorAll('form[action$="/favorite"]').forEach(function (form) {
    form.addEventListener('submit', function (e) {
      e.preventDefault();
      var action = form.getAttribute('action');
      var btn = form.querySelector('button');
      if (!btn) return;

      fetch(action, {
        method: 'POST',
        headers: { 'Accept': 'text/html' },
        credentials: 'same-origin',
        redirect: 'follow'
      })
      .then(function (res) {
        if (!res.ok) {
          // Fall back to normal form submission on error
          form.submit();
          return;
        }
        // Toggle the visual state of the heart icon
        var svg = btn.querySelector('svg');
        if (!svg) return;

        var isFilled = svg.getAttribute('fill') === 'currentColor' ||
                       svg.getAttribute('fill') === '#ef4444';
        if (isFilled) {
          // Was favorited → now unfavorited
          svg.setAttribute('fill', 'none');
          btn.classList.remove('bg-red-50', 'border-red-200', 'text-red-600');
          btn.classList.add('bg-white', 'border-slate-300', 'text-slate-600');
          // Update label text if present
          var textNode = btn.lastChild;
          if (textNode && textNode.nodeType === Node.TEXT_NODE) {
            textNode.textContent = textNode.textContent.replace('Favorited', 'Favorite').replace('Unfavorite', 'Favorite');
          }
        } else {
          // Was not favorited → now favorited
          svg.setAttribute('fill', 'currentColor');
          btn.classList.remove('bg-white', 'border-slate-300', 'text-slate-600');
          btn.classList.add('bg-red-50', 'border-red-200', 'text-red-600');
          var textNode2 = btn.lastChild;
          if (textNode2 && textNode2.nodeType === Node.TEXT_NODE) {
            textNode2.textContent = textNode2.textContent.replace('Favorite', 'Favorited');
          }
        }
      })
      .catch(function () {
        // Network error — fall back to normal form submission
        form.submit();
      });
    });
  });

  /* ------------------------------------------------------------------ */
  /*  (g) DELETE CONFIRMATION (delegated, as a safety net)              */
  /* ------------------------------------------------------------------ */
  // Templates already use inline onsubmit="return confirm(…)".  This
  // delegated handler catches any form whose action contains "/delete"
  // that might lack an inline handler.
  document.addEventListener('submit', function (e) {
    var form = e.target;
    if (!(form instanceof HTMLFormElement)) return;
    var action = form.getAttribute('action') || '';
    if (action.indexOf('/delete') === -1) return;
    // If the form already has an inline onsubmit, the browser runs that
    // first.  We only add our own prompt when there is no onsubmit attr.
    if (form.getAttribute('onsubmit')) return;
    if (!confirm('Are you sure you want to delete this? This action cannot be undone.')) {
      e.preventDefault();
    }
  });

  /* ------------------------------------------------------------------ */
  /*  (h) TAG INPUT ENHANCEMENT — auto-trim on blur                     */
  /* ------------------------------------------------------------------ */
  var tagsInput = document.getElementById('tags');
  if (tagsInput) {
    tagsInput.addEventListener('blur', function () {
      var raw = tagsInput.value;
      var trimmed = raw
        .split(',')
        .map(function (t) { return t.trim(); })
        .filter(function (t) { return t.length > 0; })
        .join(', ');
      tagsInput.value = trimmed;
    });
  }

});
