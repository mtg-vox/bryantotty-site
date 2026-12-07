/* Shared-site mobile menu behavior. Inquiries use the existing contact page. */
(() => {
    'use strict';
    const toggle = document.getElementById('menu-btn');
    const menu = document.getElementById('mobile-menu');
    toggle.setAttribute('aria-controls', 'mobile-menu');
    toggle.setAttribute('aria-expanded', 'false');
    function closeMenu() {
        menu.classList.add('hidden');
        toggle.setAttribute('aria-expanded', 'false');
    }
    toggle.addEventListener('click', () => {
        const open = toggle.getAttribute('aria-expanded') !== 'true';
        toggle.setAttribute('aria-expanded', String(open));
        menu.classList.toggle('hidden', !open);
    });
    menu.addEventListener('click', event => {
        if (event.target.closest('a')) closeMenu();
    });
    document.addEventListener('keydown', event => {
        if (event.key === 'Escape' && !menu.classList.contains('hidden')) {
            closeMenu();
            toggle.focus();
        }
    });
    window.matchMedia('(min-width: 1024px)').addEventListener('change', closeMenu);
})();
