function enhanceCodeExamples(root = document) {
    root.querySelectorAll('pre:not([data-no-copy]), code[data-copy]').forEach((source) => {
        if (source.closest('.copy-box') || (source.tagName === 'CODE' && source.closest('pre'))) return;

        const text = source.textContent.replace(/^\n/, '').replace(/\n$/, '');
        const box = document.createElement(source.tagName === 'PRE' ? 'div' : 'span');
        box.className = 'copy-box';
        const toolbar = document.createElement('span');
        toolbar.className = 'copy-toolbar';
        const label = document.createElement('span');
        label.textContent = source.dataset.copyLabel || 'Code example';
        const button = document.createElement('button');
        button.type = 'button';
        button.className = 'copy-button';
        button.textContent = 'Copy';
        button.setAttribute('aria-label', `Copy ${label.textContent.toLowerCase()}`);
        const status = document.createElement('span');
        status.className = 'copy-status';
        status.setAttribute('role', 'status');

        button.addEventListener('click', async () => {
            button.disabled = true;
            status.textContent = '';
            try {
                if (!navigator.clipboard || !navigator.clipboard.writeText) {
                    throw new Error('Clipboard unavailable');
                }
                await navigator.clipboard.writeText(text);
                status.textContent = 'Copied.';
            } catch (error) {
                const selection = window.getSelection();
                const range = document.createRange();
                range.selectNodeContents(source);
                selection.removeAllRanges();
                selection.addRange(range);
                status.textContent = 'Copy was blocked. Code selected: press Ctrl+C (Windows/Linux) or Command+C (Mac) to copy.';
            } finally {
                button.disabled = false;
            }
        });

        source.before(box);
        toolbar.append(label, button);
        box.append(toolbar, source, status);
    });
}

document.addEventListener('DOMContentLoaded', () => enhanceCodeExamples());
