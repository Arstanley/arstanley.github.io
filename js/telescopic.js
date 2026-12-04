(() => {
  const focusableSelector = [
    '.telescope-trigger',
    'a[href]',
    'button',
    'input',
    'select',
    'textarea',
    '[tabindex="0"]',
  ].join(',');

  function isAvailable(element) {
    return !element.closest('[hidden]') && !element.disabled;
  }

  function focusExpansion(detail) {
    const nestedTrigger = [...detail.querySelectorAll('.telescope-trigger')]
      .find(isAvailable);
    const nextControl = nestedTrigger
      || [...detail.querySelectorAll(focusableSelector)].find(isAvailable);

    if (nextControl) {
      nextControl.focus({ preventScroll: true });
      return;
    }

    detail.tabIndex = -1;
    detail.focus({ preventScroll: true });
  }

  function createTransition(body) {
    const reducedMotion = window.matchMedia('(prefers-reduced-motion: reduce)');
    const originalOverflow = body.style.overflow;
    let heightAnimation;
    let fadeAnimation;

    function finishHeight(animation) {
      if (heightAnimation !== animation) return;
      heightAnimation = null;
      body.style.overflow = originalOverflow;
    }

    function cancelAnimations() {
      if (heightAnimation) {
        const animation = heightAnimation;
        animation.cancel();
        finishHeight(animation);
      }
      if (fadeAnimation) {
        fadeAnimation.cancel();
        fadeAnimation = null;
      }
    }

    // A width change invalidates the measured text wrapping. Return to natural
    // layout immediately, including when a sidebar changes the available width.
    let previousWidth = body.getBoundingClientRect().width;
    if (typeof ResizeObserver === 'function') {
      const observer = new ResizeObserver(() => {
        const width = body.getBoundingClientRect().width;
        if (Math.abs(width - previousWidth) < 0.5) return;
        previousWidth = width;
        cancelAnimations();
      });
      observer.observe(body);
    } else {
      window.addEventListener('resize', cancelAnimations);
    }
    reducedMotion.addEventListener('change', cancelAnimations);

    return (update, revealedContent) => {
      const startHeight = getComputedStyle(body).height;
      cancelAnimations();
      update();
      const endHeight = getComputedStyle(body).height;

      if (reducedMotion.matches || typeof body.animate !== 'function') return;

      if (startHeight !== endHeight) {
        body.style.overflow = 'hidden';
        const animation = body.animate(
          [{ height: startHeight }, { height: endHeight }],
          { duration: 320, easing: 'cubic-bezier(0.22, 1, 0.36, 1)' },
        );
        heightAnimation = animation;
        animation.finished.then(
          () => finishHeight(animation),
          () => finishHeight(animation),
        );
      }

      if (revealedContent) {
        fadeAnimation = revealedContent.animate(
          [{ opacity: 0.35 }, { opacity: 1 }],
          { duration: 280, easing: 'ease-out' },
        );
      }
    };
  }

  function initialize() {
    document.querySelectorAll('.telescope').forEach(telescope => {
      const controls = [];
      const resetButtons = [...telescope.querySelectorAll('[data-telescope-reset]')];
      const body = telescope.querySelector('.telescope-body') || telescope;
      const transition = createTransition(body);

      telescope.querySelectorAll('.telescope-trigger').forEach(trigger => {
        const node = trigger.closest('.telescope-node');
        const detail = document.getElementById(trigger.getAttribute('aria-controls'));

        if (!node || !detail || detail.parentElement !== node) return;

        controls.push({ trigger, detail });
        trigger.hidden = false;
        trigger.setAttribute('aria-expanded', 'false');
        detail.hidden = true;

        trigger.addEventListener('click', event => {
          transition(() => {
            trigger.setAttribute('aria-expanded', 'true');
            detail.hidden = false;
            trigger.hidden = true;
            resetButtons.forEach(button => { button.hidden = false; });
            if (event.detail === 0) {
              focusExpansion(detail);
            } else {
              detail.tabIndex = -1;
              detail.focus({ preventScroll: true });
            }
          }, detail);
        });
      });

      if (controls.length > 0) telescope.classList.add('is-enhanced');

      resetButtons.forEach(button => {
        button.hidden = true;
        button.addEventListener('click', () => {
          transition(() => {
            controls.forEach(({ trigger, detail }) => {
              trigger.hidden = false;
              trigger.setAttribute('aria-expanded', 'false');
              detail.hidden = true;
            });

            const firstControl = controls.find(({ trigger }) => isAvailable(trigger));
            if (firstControl) firstControl.trigger.focus({ preventScroll: true });
            resetButtons.forEach(reset => { reset.hidden = true; });
          }, telescope.querySelector('.telescope-prose'));
        });
      });
    });
  }

  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', initialize, { once: true });
  } else {
    initialize();
  }
})();
