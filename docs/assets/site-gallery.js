const galleryLinks = [...document.querySelectorAll('a[data-gallery]')];

if (galleryLinks.length && typeof HTMLDialogElement !== 'undefined') {
  const dialog = document.createElement('dialog');
  dialog.className = 'lightbox';
  dialog.setAttribute('aria-label', 'Gallery image');
  dialog.innerHTML = `
    <div class="lightbox-inner">
      <div class="lightbox-controls">
        <button type="button" data-step="-1">Previous</button>
        <button type="button" data-step="1">Next</button>
        <button type="button" data-close autofocus>Close</button>
      </div>
      <figure class="lightbox-figure">
        <img alt="">
        <figcaption aria-live="polite"></figcaption>
      </figure>
    </div>`;
  document.body.append(dialog);

  const image = dialog.querySelector('img');
  const caption = dialog.querySelector('figcaption');
  let currentIndex = 0;
  let opener;

  function showImage(index) {
    currentIndex = (index + galleryLinks.length) % galleryLinks.length;
    const link = galleryLinks[currentIndex];
    image.alt = link.querySelector('img').alt;
    image.src = link.href;
    caption.textContent = `${image.alt} (${currentIndex + 1} of ${galleryLinks.length})`;
  }

  galleryLinks.forEach((link, index) => {
    link.addEventListener('click', event => {
      if (event.ctrlKey || event.metaKey || event.shiftKey || event.altKey) return;
      event.preventDefault();
      opener = link;
      showImage(index);
      dialog.showModal();
    });
  });

  dialog.addEventListener('click', event => {
    if (event.target === dialog || event.target.hasAttribute('data-close')) dialog.close();
    if (event.target.hasAttribute('data-step')) showImage(currentIndex + Number(event.target.dataset.step));
  });

  dialog.addEventListener('keydown', event => {
    if (event.key !== 'ArrowLeft' && event.key !== 'ArrowRight') return;
    event.preventDefault();
    showImage(currentIndex + (event.key === 'ArrowLeft' ? -1 : 1));
  });

  dialog.addEventListener('close', () => opener.focus({ preventScroll: true }));
}
