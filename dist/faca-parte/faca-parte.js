const form = document.querySelector('#support-form');
const steps = [...form.querySelectorAll('.form-step')];
const items = [...document.querySelectorAll('.step-list li')];
const progress = document.querySelector('.progress-track');
const back = document.querySelector('#back');
const next = document.querySelector('#next');
const error = document.querySelector('#form-status');
const profile = form.elements.profile;
const age = form.elements.adult;
const phone = form.elements.phone;
const channel = form.elements.channel;
const modes = [...form.querySelectorAll('[name="modes"]')];
let current = 0;
let finished = false;

function condition(id, visible) {
  const section = document.getElementById(id);
  section.hidden = !visible;
  section.disabled = !visible;
}

function refreshConditions() {
  const selected = new Set(modes.filter(input => input.checked).map(input => input.value));
  condition('organization', Boolean(profile.value && profile.value !== 'Pessoa física'));
  condition('volunteer', selected.has('voluntariado') || selected.has('servicos'));
  condition('financial', selected.has('financeiro'));
  condition('materials', selected.has('materiais'));
  condition('partnership', selected.has('parceria'));
  document.querySelector('#minor').hidden = age.value !== 'Não';
  phone.required = channel.value === 'WhatsApp' || channel.value === 'Telefone';
}

function showStep(focus = true) {
  steps.forEach((step, index) => { step.hidden = index !== current; });
  items.forEach((item, index) => {
    item.classList.toggle('is-current', current === index);
    item.classList.toggle('is-complete', index < current);
    if (index === current) item.setAttribute('aria-current', 'step');
    else item.removeAttribute('aria-current');
  });
  const percent = (current + 1) * 20;
  progress.setAttribute('aria-valuenow', percent);
  document.querySelector('#progress-fill').style.width = percent + '%';
  document.querySelector('#step-indicator').textContent = 'Etapa ' + (current + 1) + ' de 5';
  back.hidden = current === 0;
  next.textContent = current === 4 ? 'Enviar formulário' : 'Continuar';
  error.hidden = true;
  if (focus) steps[current].querySelector('h2').focus();
}

function showError(message, field) {
  error.textContent = message;
  error.hidden = false;
  field.focus();
}

phone.addEventListener('input', () => {
  const digits = phone.value.replace(/\D/g, '').slice(0, 11);
  const local = digits.slice(2);
  const split = digits.length === 11 ? 5 : 4;
  phone.value = digits.length <= 2 ? digits : '(' + digits.slice(0, 2) + ') ' +
    local.slice(0, split) + (local.length > split ? '-' + local.slice(split) : '');
});
form.addEventListener('change', refreshConditions);
back.addEventListener('click', () => {
  current -= 1;
  showStep();
});
form.addEventListener('submit', async event => {
  event.preventDefault();
  if (finished) return;
  refreshConditions();
  if (current === 1 && !modes.some(input => input.checked)) {
    showError('Escolha pelo menos uma forma de contribuir.', modes[0]);
    return;
  }
  const invalid = [...steps[current].querySelectorAll('input, select, textarea')].find(field =>
    field.willValidate && (!field.validity.valid || (field.required && !field.checked &&
      field.type !== 'checkbox' && !field.value.trim()))
  );
  if (invalid) {
    showError(invalid.dataset.error || 'Confira este campo para continuar.', invalid);
    return;
  }
  if (current < steps.length - 1) {
    current += 1;
    showStep();
    return;
  }
  finished = true;
  next.disabled = true;
  back.disabled = true;
  next.textContent = 'Enviando…';
  try {
    await window.enviarICC(form, 'apoiadores');
  } catch (failure) {
    finished = false;
    next.disabled = false;
    back.disabled = false;
    next.textContent = 'Tentar novamente';
    error.textContent = failure instanceof TypeError ? 'O serviço de envio está indisponível.' : failure.message;
    error.hidden = false;
    return;
  }
  form.reset();
  delete form.dataset.payload;
  document.querySelector('.form-aside').hidden = true;
  form.hidden = true;
  const result = document.querySelector('#demo-result');
  document.querySelector('.form-layout').classList.add('is-complete');
  result.hidden = false;
  result.querySelector('h2').focus();
});

const preset = new URLSearchParams(location.search).get('modalidade');
modes.forEach(input => { input.checked = input.value === preset; });
refreshConditions();
showStep(false);

form.hidden = false;

