/* Visual Paper Reader interactions; no external services or storage. */
(() => {
  'use strict';
  const $ = (selector, root = document) => root.querySelector(selector);
  const $$ = (selector, root = document) => Array.from(root.querySelectorAll(selector));

  const progress = $('#read-progress');
  if (progress) {
    const update = () => {
      const doc = document.documentElement;
      const total = Math.max(1, doc.scrollHeight - doc.clientHeight);
      progress.style.width = `${Math.max(0, Math.min(100, (doc.scrollTop / total) * 100))}%`;
    };
    window.addEventListener('scroll', update, {passive:true});
    window.addEventListener('resize', update);
    update();
  }

  const links = $$('.toc a[href^="#"]');
  const sections = links.map(a => document.getElementById(a.getAttribute('href').slice(1))).filter(Boolean);
  if ('IntersectionObserver' in window && sections.length) {
    const observer = new IntersectionObserver(entries => {
      entries.forEach(entry => {
        if (entry.isIntersecting) {
          links.forEach(link => link.classList.toggle('active', link.getAttribute('href') === `#${entry.target.id}`));
        }
      });
    }, { rootMargin: '-15% 0px -75% 0px' });
    sections.forEach(s => observer.observe(s));
  }

  const main = $('.main');
  const modeButtons = $$('.mode-choice');
  modeButtons.forEach(button => button.addEventListener('click', () => {
    const mode = button.dataset.mode;
    if (!['all', 'chinese', 'focus'].includes(mode) || !main) return;
    main.classList.remove('mode-chinese', 'mode-focus');
    if (mode !== 'all') main.classList.add(`mode-${mode}`);
    modeButtons.forEach(b => {
      b.classList.toggle('active', b === button);
      b.setAttribute('aria-pressed', String(b === button));
    });
  }));

  // Source figures are deliberately linked, not redistributed. Display a clear
  // fallback when the remote image host blocks cross-origin hotlinking/offline use.
  $$('img[data-remote-figure="true"]').forEach(img => {
    const markUnavailable = () => {
      const figure = img.closest('.original-figure');
      if (figure) figure.classList.add('remote-unavailable');
      const hint = figure && $('.remote-figure-hint', figure);
      if (hint) hint.textContent = '作者原图暂时无法从在线镜像载入。请使用下方「查看来源」核对论文原图；教学图和公式仍可离线查看。';
    };
    img.addEventListener('error', markUnavailable);
    if (img.complete && img.naturalWidth === 0) markUnavailable();
  });

  const dialog = $('#zoom-dialog');
  const zoomBody = $('.zoom-body');
  $$('.zoom-trigger').forEach(button => button.addEventListener('click', () => {
    if (!dialog || !zoomBody || typeof dialog.showModal !== 'function') return;
    const figure = button.closest('.figure');
    const visual = figure && $('.figure-canvas img, .figure-canvas svg', figure);
    if (!visual) return;
    zoomBody.replaceChildren(visual.cloneNode(true));
    dialog.showModal();
  }));
  if (dialog) dialog.addEventListener('close', () => { if (zoomBody) zoomBody.replaceChildren(); });

  $$('.quiz-card').forEach(card => {
    const button = $('.quiz-check', card);
    const result = $('.quiz-result', card);
    if (!button || !result) return;
    button.addEventListener('click', () => {
      const choice = $('input[type="radio"]:checked', card);
      if (!choice) { result.textContent = '请先选择一个答案。'; return; }
      const correct = choice.value === card.dataset.answer;
      result.textContent = correct ? `正确。${card.dataset.explanation || ''}` : '暂不正确。回到对应的图解和正文，再试一次。';
      result.style.color = correct ? '#267044' : '#a15b41';
    });
  });
})();
