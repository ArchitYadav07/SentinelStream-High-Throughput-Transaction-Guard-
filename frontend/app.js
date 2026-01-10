// Configuration
const API_URL = "http://localhost:8000";

// 1. NAVIGATION LOGIC
function setupNavigation() {
    const navItems = document.querySelectorAll('.nav-item[data-target]');
    const sections = document.querySelectorAll('.content-section');
    const title = document.getElementById('page-title');

    navItems.forEach(item => {
        item.addEventListener('click', (e) => {
            e.preventDefault();
            const target = item.getAttribute('data-target');

            // Toggle Visibility
            sections.forEach(s => s.classList.add('hidden'));
            document.getElementById(target).classList.remove('hidden');

            // Update Sidebar UI
            navItems.forEach(i => i.classList.remove('active', 'bg-gray-800', 'text-white'));
            item.classList.add('active', 'bg-gray-800', 'text-white');

            // Update Header Title
            title.innerText = item.innerText.trim();

            // Load Data if necessary
            if (target === 'transactions-page') loadTransactions();
        });
    });
}

// 2. DATA FETCHING (FASTAPI CONNECTION)
async function loadTransactions() {
    const tableBody = document.getElementById('tx-table-body');
    tableBody.innerHTML = `<tr><td colspan="6" class="p-10 text-center text-gray-400">Loading analysis...</td></tr>`;

    try {
        const response = await fetch(`${API_URL}/transactions`, {
            headers: { 'Authorization': `Bearer ${localStorage.getItem('token')}` }
        });
        const data = await response.json();

        tableBody.innerHTML = data.map(tx => `
            <tr class="border-b hover:bg-gray-50 transition">
                <td class="p-5 font-medium">${tx.id}</td>
                <td class="p-5">${tx.user}</td>
                <td class="p-5">${tx.country}</td>
                <td class="p-5 font-bold">$${tx.amount.toFixed(2)}</td>
                <td class="p-5 font-mono ${tx.score > 0.7 ? 'text-red-500 font-bold' : ''}">${tx.score}</td>
                <td class="p-5">
                    <span class="px-3 py-1 rounded-full text-[10px] font-bold ${tx.status === 'SAFE' ? 'bg-green-100 text-green-700' : 'bg-red-100 text-red-700'}">
                        ${tx.status}
                    </span>
                </td>
            </tr>
        `).join('');
    } catch (err) {
        tableBody.innerHTML = `<tr><td colspan="6" class="p-10 text-center text-red-400">Error connecting to Intelligence Layer</td></tr>`;
    }
}

// 3. CHART INITIALIZATION
function initChart() {
    const ctx = document.getElementById('riskChart').getContext('2d');
    new Chart(ctx, {
        type: 'bar',
        data: {
            labels: ['03 Wed', '04 Thu', '05 Fri', '06 Sat', '07 Sun', '08 Mon', '09 Tue'],
            datasets: [{
                label: 'Transactions',
                data: [42, 38, 45, 62, 55, 40, 48],
                backgroundColor: '#e5e7eb',
                hoverBackgroundColor: '#000000',
                borderRadius: 8
            }]
        },
        options: {
            plugins: { legend: { display: false } },
            scales: { y: { beginAtZero: true, grid: { display: false } }, x: { grid: { display: false } } }
        }
    });
}

// Start everything
document.addEventListener('DOMContentLoaded', () => {
    setupNavigation();
    initChart();
});

async function loadTransactions() {
    const tableBody = document.getElementById('tx-table-body');
    const token = localStorage.getItem('token'); // Retrieved from your Week 4 Login logic

    try {
        const response = await fetch("http://localhost:8000/transactions", {
            headers: { "Authorization": `Bearer ${token}` }
        });

        if (!response.ok) throw new Error("API Connection Failed");

        const transactions = await response.json();
        
        tableBody.innerHTML = transactions.map(tx => `
            <tr class="border-b hover:bg-gray-50 transition">
                <td class="p-5 font-medium">${tx.transaction_id}</td>
                <td class="p-5">${tx.user_name}</td>
                <td class="p-5">${tx.country}</td>
                <td class="p-5 font-bold">$${tx.amount.toFixed(2)}</td>
                <td class="p-5 font-mono ${tx.fraud_score > 0.8 ? 'text-red-600 font-bold' : ''}">
                    ${tx.fraud_score}
                </td>
                <td class="p-5">
                    <span class="px-3 py-1 rounded-full text-[10px] font-bold ${tx.status === 'SAFE' ? 'bg-green-100 text-green-700' : 'bg-red-100 text-red-700'}">
                        ${tx.status}
                    </span>
                </td>
            </tr>
        `).join('');
    } catch (err) {
        console.error("Database fetch failed:", err);
    }
}