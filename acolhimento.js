(() => {
  'use strict';

  const form = document.getElementById('acolhimento-form');
  if (!form) return;

  const steps = [...form.querySelectorAll('.form-step')];
  const stepItems = [...document.querySelectorAll('#step-list li')];
  const indicator = document.getElementById('step-indicator');
  const progress = document.querySelector('.progress-track');
  const progressFill = document.getElementById('progress-fill');
  const status = document.getElementById('form-status');
  const backButton = document.getElementById('back-button');
  const nextButton = document.getElementById('next-button');
  const complete = document.getElementById('demo-complete');
  let currentStep = 0;
  let finishing = false;

  function clearError(control) {
    const target = control.id === 'channel-group' ? control : control;
    const error = document.getElementById(`${target.id}-error`);
    error?.remove();
    target.removeAttribute('aria-invalid');
    target.removeAttribute('aria-describedby');
  }

  function showError(control, message) {
    clearError(control);
    const error = document.createElement('span');
    error.className = 'field-error';
    error.id = `${control.id}-error`;
    error.textContent = message;
    const wrapper = control.closest('.field, .choice-group, .consent');
    if (wrapper?.classList.contains('consent')) wrapper.insertAdjacentElement('afterend', error);
    else wrapper?.append(error);
    control.setAttribute('aria-invalid', 'true');
    control.setAttribute('aria-describedby', error.id);
  }

  function phoneDigits(value) {
    return value.replace(/\D/g, '').slice(0, 11);
  }

  function formatPhone(value) {
    const digits = phoneDigits(value);
    if (digits.length < 3) return digits.length === 2 ? `(${digits})` : digits;
    const ddd = digits.slice(0, 2);
    const local = digits.slice(2);
    if (local.length <= 4) return `(${ddd}) ${local}`;
    const split = local.length > 8 ? 5 : 4;
    return `(${ddd}) ${local.slice(0, split)}-${local.slice(split)}`;
  }

  function validPhone(value) {
    const digits = phoneDigits(value);
    return (digits.length === 10 || digits.length === 11) && /^[1-9]{2}/.test(digits) && !/^(\d)\1+$/.test(digits);
  }

  function updateConditional() {
    const diagnosisYes = document.getElementById('diagnosis').value === 'yes';
    document.getElementById('cardiopathy-field').hidden = !diagnosisYes;
    document.getElementById('financial-field').hidden = !document.getElementById('need-financial').checked;
    document.getElementById('need-other-field').hidden = !document.getElementById('need-other').checked;

    const channel = form.querySelector('input[name="channel"]:checked')?.value;
    for (const [value, id] of [['whatsapp', 'whatsapp'], ['phone', 'phone'], ['email', 'email']]) {
      const field = document.getElementById(`${id}-field`);
      const control = document.getElementById(id);
      field.hidden = channel !== value;
      control.required = channel === value;
      if (field.hidden) clearError(control);
    }

    const relationship = document.getElementById('relationship').value;
    const thirdParty = document.getElementById('third-party-consent');
    const thirdPartyInput = document.getElementById('third-party');
    thirdParty.hidden = !relationship || relationship === 'self';
    thirdPartyInput.required = !thirdParty.hidden;
    if (thirdParty.hidden) clearError(thirdPartyInput);
  }

  function validateStep() {
    const step = steps[currentStep];
    let firstInvalid = null;
    let invalidCount = 0;

    for (const control of step.querySelectorAll('input[required], select[required], textarea[required]')) {
      if (control.closest('[hidden]')) continue;
      let valid = control.type === 'checkbox' ? control.checked : !!control.value.trim();
      if (valid && control.type === 'email') valid = control.checkValidity();
      if (valid && control.type === 'tel') valid = validPhone(control.value);
      if (valid && control.id === 'name') valid = control.value.trim().split(/\s+/).length >= 2;
      if (!valid) {
        showError(control, control.dataset.error || 'Preencha este campo para continuar.');
        firstInvalid ||= control;
        invalidCount++;
      } else clearError(control);
    }

    if (currentStep === 3 && !form.querySelector('input[name="channel"]:checked')) {
      const group = document.getElementById('channel-group');
      showError(group, 'Escolha como prefere ser contatado(a).');
      firstInvalid ||= group.querySelector('input');
      invalidCount++;
    }

    if (invalidCount) {
      status.textContent = invalidCount === 1 ? 'Há um campo que precisa da sua atenção.' : 'Confira os campos destacados antes de continuar.';
      status.hidden = false;
      firstInvalid?.focus();
      return false;
    }
    status.hidden = true;
    return true;
  }

  function renderStep(focusHeading = false) {
    steps.forEach((step, index) => { step.hidden = index !== currentStep; });
    stepItems.forEach((item, index) => {
      item.classList.toggle('is-current', index === currentStep);
      item.classList.toggle('is-complete', index < currentStep);
      if (index === currentStep) item.setAttribute('aria-current', 'step');
      else item.removeAttribute('aria-current');
    });
    indicator.textContent = `Etapa ${currentStep + 1} de ${steps.length}`;
    const percent = Math.round(((currentStep + 1) / steps.length) * 100);
    progress.setAttribute('aria-valuenow', String(percent));
    progressFill.style.width = `${percent}%`;
    backButton.hidden = currentStep === 0;
    nextButton.innerHTML = currentStep === steps.length - 1
      ? 'Concluir demonstração <span aria-hidden="true">→</span>'
      : 'Continuar <span aria-hidden="true">→</span>';
    status.hidden = true;
    updateConditional();
    if (focusHeading) {
      const heading = steps[currentStep].querySelector('h2');
      heading.setAttribute('tabindex', '-1');
      heading.focus({ preventScroll: true });
      document.getElementById('form-panel').scrollIntoView({ behavior: 'smooth', block: 'start' });
    }
  }

  form.addEventListener('input', event => {
    const control = event.target;
    if (control.matches('input[type="tel"]')) control.value = formatPhone(control.value);
    if (control.id) clearError(control);
  });
  form.addEventListener('change', event => {
    if (event.target.name === 'channel') clearError(document.getElementById('channel-group'));
    updateConditional();
  });

  form.addEventListener('submit', event => {
    event.preventDefault();
    if (finishing || !validateStep()) return;
    if (currentStep < steps.length - 1) {
      currentStep++;
      renderStep(true);
      return;
    }
    finishing = true;
    nextButton.disabled = true;
    nextButton.textContent = 'Finalizando demonstração…';
    window.setTimeout(() => {
      form.hidden = true;
      complete.hidden = false;
      document.querySelector('.form-aside').hidden = true;
      document.querySelector('.form-layout').classList.add('is-complete');
      complete.focus();
      finishing = false;
    }, 350);
  });

  backButton.addEventListener('click', () => {
    if (currentStep > 0) {
      currentStep--;
      renderStep(true);
    }
  });

  document.getElementById('restart-button').addEventListener('click', () => {
    form.reset();
    form.querySelectorAll('[aria-invalid]').forEach(clearError);
    currentStep = 0;
    form.hidden = false;
    complete.hidden = true;
    document.querySelector('.form-aside').hidden = false;
    document.querySelector('.form-layout').classList.remove('is-complete');
    nextButton.disabled = false;
    renderStep(true);
  });

  renderStep();
})();
