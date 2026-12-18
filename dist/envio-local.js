window.enviarICC = async (form, route) => {
  const fields = Object.create(null);
  for (const control of form.elements) {
    if (!control.name || control.matches(':disabled')) continue;
    if (['radio', 'checkbox'].includes(control.type) && !control.checked) continue;
    if (control.closest('[hidden]:not(.form-step)')) continue;
    (fields[control.name] ??= []).push(control.value);
  }
  const snapshot = JSON.stringify(fields);
  if (form.dataset.payload !== snapshot) {
    form.dataset.payload = snapshot;
    form.dataset.requestId = crypto.randomUUID();
  }
  let response;
  try {
    response = await fetch('/api/formularios', {
      method: 'POST',
      referrerPolicy: 'strict-origin',
      headers: {'Content-Type': 'application/json'},
      body: JSON.stringify({id: form.dataset.requestId, form: route, fields}),
      signal: AbortSignal.timeout(45000),
    });
  } catch (error) {
    if (error.name === 'TimeoutError' || error.name === 'AbortError') {
      throw new Error('O envio demorou mais que o esperado. Suas respostas continuam no formulário.');
    }
    throw error;
  }
  const contentType = response.headers.get('content-type') || '';
  const result = contentType.includes('application/json')
    ? await response.json().catch(() => null)
    : null;
  if (!response.ok || result?.id !== form.dataset.requestId) {
    if (response.status === 404 || response.status === 405) {
      throw new Error('O serviço de envio não está disponível nesta versão do site.');
    }
    const message = !response.ok && typeof result?.error === 'string'
      ? result.error
      : 'Não foi possível confirmar o envio. Suas respostas continuam no formulário.';
    throw new Error(message);
  }
  return result.id;
};
