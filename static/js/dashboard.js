/* Live chair status polling */
async function refreshChairs() {
    try {
        const res = await fetch('/api/chair-status');
        if (!res.ok) return;
        const data = await res.json();
        data.chairs.forEach(c => {
            const card = document.querySelector(`.chair-card[data-chair-id="${c.id}"]`);
            if (!card) return;

            card.className = `chair-card ${c.status}`;
            const badge = card.querySelector('.status-badge');
            if (badge) {
                badge.className = `status-badge ${c.status}`;
                badge.innerHTML = `<span class="dot"></span>${c.status}`;
            }

            const info = document.getElementById(`info-${c.id}`);
            const actions = document.getElementById(`actions-${c.id}`);

            if (c.status === 'occupied' && c.employee) {
                info.innerHTML = `
                    <div class="info-row"><i class="fa-solid fa-user-tie"></i> ${c.employee}</div>
                    <div class="info-row"><i class="fa-solid fa-user"></i> ${c.customer || '—'}</div>
                    <div class="info-row"><i class="fa-solid fa-clock"></i> In: ${c.in_time || '—'}</div>`;
                actions.innerHTML = c.visit_id ? `
                    <a href="/visits/${c.visit_id}" class="btn btn-primary btn-sm">
                        <i class="fa-solid fa-arrow-right"></i> Manage
                    </a>` : '';
            } else if (c.status === 'free') {
                info.innerHTML = `<div class="info-row text-muted"><i class="fa-solid fa-check-circle" style="color:var(--success);"></i> Available for next customer</div>`;
                actions.innerHTML = `
                    <a href="/visits/new?chair_id=${c.id}" class="btn btn-success btn-sm">
                        <i class="fa-solid fa-plus"></i> Assign
                    </a>`;
            } else {
                info.innerHTML = `<div class="info-row text-muted"><i class="fa-solid fa-broom"></i> Cleaning</div>`;
                actions.innerHTML = '';
            }
        });
    } catch (e) {
        console.warn('Chair refresh failed', e);
    }
}

refreshChairs();
setInterval(refreshChairs, 8000); // every 8 seconds