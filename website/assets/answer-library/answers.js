(() => {
  const $ = id => document.getElementById(id);
  const gate = $('gate'), library = $('library'), secret = $('secret');
  const unit = $('unit'), query = $('query'), list = $('answers');
  const bytes = value => Uint8Array.from(atob(value), c => c.charCodeAt(0));
  const tqc = $('answer-library').dataset.course === 'tqc';
  let answers = [];
  let generation = 0;

  function lock() {
    generation++;
    answers = [];
    list.replaceChildren();
    unit.length = 1;
    query.value = secret.value = '';
    library.hidden = true;
    gate.hidden = false;
    $('notice').textContent = '已上鎖。請重新輸入教材密碼。';
  }

  function render() {
    const term = query.value.trim().toLowerCase();
    const matches = answers.filter(p =>
      (!unit.value || String(p.unit) === unit.value) &&
      (p.id + ' ' + p.title).toLowerCase().includes(term)
    );
    $('count').textContent = matches.length ? '共 ' + matches.length + ' 題' : '找不到題目，請換個關鍵字或單元。';
    list.replaceChildren();
    for (const p of matches) {
      const item = document.createElement('details');
      const title = document.createElement('summary');
      const id = document.createElement('b');
      id.textContent = p.id;
      title.append(id, p.title);
      const actions = document.createElement('div');
      actions.className = 'controls';
      const link = document.createElement('a');
      const params = new URLSearchParams({unit: p.unit, problem: p.id});
      if (tqc) params.set('catalog', 'tqc');
      const course = tqc ? 'tqc' : 'snakify-cpp';
      link.href = `https://danny-owo.github.io/butterfly_judger/${course}/?${params}`;
      link.target = '_blank';
      link.rel = 'noopener noreferrer';
      link.textContent = '開啟原題 ↗';
      const pre = document.createElement('pre');
      pre.textContent = p.code;
      const copy = document.createElement('button');
      copy.textContent = '複製程式碼';
      copy.onclick = async () => {
        try {
          await navigator.clipboard.writeText(p.code);
          copy.textContent = '已複製';
        } catch {
          window.getSelection().selectAllChildren(pre);
          copy.textContent = '已選取，請手動複製';
        }
      };
      actions.append(link, copy);
      item.append(title, actions, pre);
      list.append(item);
    }
  }

  gate.onsubmit = async event => {
    event.preventDefault();
    const attempt = ++generation;
    const button = gate.querySelector('button');
    button.disabled = true;
    $('notice').textContent = '解密中…';
    try {
      if (!window.crypto?.subtle) throw Error('請使用 HTTPS 或 localhost 開啟本頁。');
      const password = new TextEncoder().encode(secret.value);
      secret.value = '';
      const base = await crypto.subtle.importKey('raw', password, 'PBKDF2', false, ['deriveKey']);
      password.fill(0);
      const data = window.answerBundle || await fetch('./answers.json', {cache: 'no-cache'}).then(r => r.json());
      const key = await crypto.subtle.deriveKey({
        name: 'PBKDF2', hash: 'SHA-256', salt: bytes(data.salt), iterations: 600000
      }, base, {name: 'AES-GCM', length: 256}, false, ['decrypt']);
      const plain = await crypto.subtle.decrypt({name: 'AES-GCM', iv: bytes(data.iv)}, key, bytes(data.ciphertext));
      if (attempt !== generation) return;
      answers = JSON.parse(new TextDecoder().decode(plain));
      for (const number of new Set(answers.map(p => p.unit))) {
        unit.add(new Option('第 ' + number + (tqc ? ' 類' : ' 單元'), number));
      }
      render();
      gate.hidden = true;
      library.hidden = false;
      query.focus();
    } catch (error) {
      if (attempt !== generation) return;
      $('notice').textContent = error.name === 'OperationError' ? '密碼錯誤或檔案損毀，請再試一次。' :
        (window.crypto?.subtle ? '無法載入解答，請重新整理。' : error.message);
      secret.focus();
    } finally {
      button.disabled = false;
    }
  };
  unit.onchange = query.oninput = render;
  $('lock').onclick = () => { lock(); secret.focus(); };
  window.addEventListener('pagehide', lock);
})();
