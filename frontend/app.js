const API_BASE = "";

const personas = {
    sysadmin: {
        role: "DevOps & Infrastructure Lead",
        groups: "devops, sudo",
        github: "@paypulse-sysadmin (Org Owner)",
        access: "Full Linux root authority. GitHub Org Admin. Configures CI/CD secrets, branch protection rules, and AWS EC2 credentials."
    },
    alex: {
        role: "Senior Backend Developer",
        groups: "developers, devops",
        github: "@alex-senior-dev (Maintainer)",
        access: "Full read/write on /src, owner of .env (chmod 600). Delegated sudo for service restart. Mandatory approver on all GitHub PRs to main. Releases tags."
    },
    sam: {
        role: "Junior Backend Developer",
        groups: "developers",
        github: "@sam-junior-dev (Contributor)",
        access: "Read/write on /src via SGID (2775). DENIED access to production .env. Zero sudo authorization. Pushes feature branches, opens PRs for code review."
    },
    rachel: {
        role: "QA Automation Engineer",
        groups: "qa-team",
        github: "@rachel-qa-eng (Triage & QA)",
        access: "Execution rights on test scripts. Read-only streaming access to /var/log/paypulse/app.log. Blocked from modifying source. Reviews PR test coverage."
    },
    david: {
        role: "Financial Data Analyst Intern",
        groups: "analysts",
        github: "@david-intern-analyst (Read-Only)",
        access: "Restricted shell. Read-only permissions on /reports/ directory. Strictly forbidden from viewing code, server logs, or pushing Git commits."
    }
};

function renderPersona(userKey) {
    const p = personas[userKey];
    document.getElementById("persona-details").innerHTML = `
        <p><strong>Active Persona:</strong> <code>${userKey}</code></p>
        <p><strong>Corporate Role:</strong> ${p.role}</p>
        <p><strong>GitHub Identity:</strong> <code>${p.github}</code></p>
        <p><strong>Linux Groups:</strong> <code>${p.groups}</code></p>
        <p><strong>Filesystem & Git Authority:</strong> ${p.access}</p>
    `;
}

async function fetchMetrics() {
    try {
        const res = await fetch(`${API_BASE}/api/v1/system/metrics`);
        if (res.ok) {
            const data = await res.json();
            document.getElementById("metric-cpu").innerText = `${data.cpu_usage_percent}%`;
            document.getElementById("cpu-bar").style.width = `${data.cpu_usage_percent}%`;
            
            document.getElementById("metric-ram").innerText = `${data.memory_used_mb} MB`;
            document.getElementById("ram-bar").style.width = `${data.memory_percent}%`;
            
            document.getElementById("metric-disk").innerText = `${data.disk_percent}%`;
            document.getElementById("disk-bar").style.width = `${data.disk_percent}%`;
        }
    } catch (e) {
        console.warn("Telemetry fetch paused:", e);
    }
}

async function fetchHealth() {
    try {
        const res = await fetch(`${API_BASE}/health`);
        const dot = document.getElementById("api-status-dot");
        const text = document.getElementById("api-status-text");
        if (res.ok) {
            const data = await res.json();
            dot.className = "status-indicator online";
            text.innerText = `Online (${data.environment}) | DB: ${data.database} (${data.engine})`;
            document.getElementById("metric-uptime").innerText = `Uptime: ${data.uptime_seconds}s`;
        } else {
            dot.className = "status-indicator";
            text.innerText = "API Degraded";
        }
    } catch (e) {
        document.getElementById("api-status-dot").className = "status-indicator";
        document.getElementById("api-status-text").innerText = "API Offline (Will be live on Day 3 via Nginx)";
    }
}

async function fetchTransactions() {
    try {
        const res = await fetch(`${API_BASE}/api/v1/payments/transactions`);
        const tbody = document.getElementById("transaction-tbody");
        if (res.ok) {
            const txs = await res.json();
            if (txs.length === 0) {
                tbody.innerHTML = `<tr><td colspan="8" class="text-center">No transactions recorded in PostgreSQL yet. Submit the form above!</td></tr>`;
                return;
            }
            tbody.innerHTML = txs.map(t => `
                <tr>
                    <td><code>${t.reference_id}</code></td>
                    <td>${t.customer_email}</td>
                    <td>${t.amount.toFixed(2)} ${t.currency}</td>
                    <td>₹${t.fx_rate.toFixed(4)}</td>
                    <td><strong>₹${t.net_amount.toFixed(2)}</strong></td>
                    <td><span class="${t.risk_score >= 35 ? 'tag-risk-med' : 'tag-risk-low'}">${t.risk_verdict} (${t.risk_score})</span></td>
                    <td><span class="tag-success">${t.status}</span></td>
                    <td>${t.created_at}</td>
                </tr>
            `).join("");
        }
    } catch (e) {
        console.error("Ledger fetch error:", e);
    }
}

document.getElementById("payment-form").addEventListener("submit", async (e) => {
    e.preventDefault();
    const btn = document.getElementById("btn-submit-payment");
    const alertBox = document.getElementById("payment-alert");
    btn.disabled = true;
    btn.innerText = "Settling with PostgreSQL & AI Engine...";

    const payload = {
        customer_email: document.getElementById("customer_email").value,
        amount: parseFloat(document.getElementById("amount").value),
        currency: document.getElementById("currency").value,
        payment_method: document.getElementById("payment_method").value
    };

    try {
        const res = await fetch(`${API_BASE}/api/v1/payments/charge`, {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify(payload)
        });
        const data = await res.json();
        alertBox.classList.remove("hidden", "danger", "success");
        if (res.ok) {
            alertBox.classList.add("success");
            alertBox.innerHTML = `✅ <strong>Committed to PostgreSQL!</strong> Ref: <code>${data.reference_id}</code> | Settled: ₹${data.net_amount} INR | AI Risk: ${data.risk_verdict} (${data.risk_score}/100)`;
            document.getElementById("amount").value = "";
            fetchTransactions();
            fetchMetrics();
        } else {
            alertBox.classList.add("danger");
            alertBox.innerText = `❌ Error: ${data.detail || "Payment rejected"}`;
        }
    } catch (err) {
        alertBox.classList.remove("hidden");
        alertBox.classList.add("danger");
        alertBox.innerText = `❌ Network Error: Unable to contact payment backend.`;
    } finally {
        btn.disabled = false;
        btn.innerText = "Execute Charge";
    }
});

document.querySelectorAll(".btn-persona").forEach(btn => {
    btn.addEventListener("click", () => {
        document.querySelectorAll(".btn-persona").forEach(b => b.classList.remove("active"));
        btn.classList.add("active");
        renderPersona(btn.dataset.user);
    });
});

document.getElementById("btn-refresh-ledger").addEventListener("click", fetchTransactions);

// Initialization
renderPersona("alex");
fetchHealth();
fetchMetrics();
fetchTransactions();
setInterval(fetchMetrics, 5000);
setInterval(fetchHealth, 10000);
