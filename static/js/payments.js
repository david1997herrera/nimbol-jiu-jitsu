// Versión: 3.0 - URLs corregidas para blueprints
function approvePayment(paymentId) {
    console.log('Aprobando pago:', paymentId);
    console.log('URL que se usará:', `/admin/payments/${paymentId}/approve`);
    if (confirm('¿Aprobar este pago?')) {
        fetch(`/admin/payments/${paymentId}/approve`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            }
        })
        .then(response => response.json())
        .then(data => {
            if (data.success) {
                location.reload();
            } else {
                alert('Error al aprobar el pago');
            }
        })
        .catch(error => {
            console.error('Error:', error);
            alert('Error al aprobar el pago');
        });
    }
}

function rejectPayment(paymentId) {
    console.log('Rechazando pago:', paymentId);
    const reason = prompt('Motivo del rechazo:');
    if (reason) {
        fetch(`/admin/payments/${paymentId}/reject`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({reason: reason})
        })
        .then(response => response.json())
        .then(data => {
            if (data.success) {
                location.reload();
            } else {
                alert('Error al rechazar el pago');
            }
        })
        .catch(error => {
            console.error('Error:', error);
            alert('Error al rechazar el pago');
        });
    }
}

function editPayment(paymentId) {
    // Implementar edición de pago
    alert('Función de editar en desarrollo');
}

// Filtros
document.addEventListener('DOMContentLoaded', function() {
    const statusFilter = document.getElementById('statusFilter');
    const methodFilter = document.getElementById('methodFilter');
    const dateFilter = document.getElementById('dateFilter');
    const table = document.getElementById('paymentsTable');
    
    function filterTable() {
        const statusValue = statusFilter.value;
        const methodValue = methodFilter.value;
        const dateValue = dateFilter.value;
        
        const rows = table.querySelectorAll('tbody tr');
        
        rows.forEach(row => {
            const status = row.getAttribute('data-status');
            const method = row.getAttribute('data-method');
            const date = row.getAttribute('data-date');
            
            let showRow = true;
            
            if (statusValue && status !== statusValue) showRow = false;
            if (methodValue && method !== methodValue) showRow = false;
            if (dateValue && date !== dateValue) showRow = false;
            
            row.style.display = showRow ? '' : 'none';
        });
    }
    
    if (statusFilter) statusFilter.addEventListener('change', filterTable);
    if (methodFilter) methodFilter.addEventListener('change', filterTable);
    if (dateFilter) dateFilter.addEventListener('change', filterTable);
});

function clearFilters() {
    document.getElementById('statusFilter').value = '';
    document.getElementById('methodFilter').value = '';
    document.getElementById('dateFilter').value = '';
    
    const rows = document.querySelectorAll('#paymentsTable tbody tr');
    rows.forEach(row => {
        row.style.display = '';
    });
}
