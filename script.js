// Set today's date in the transaction form
const dateInput = document.getElementById("transactionDate");

if (dateInput) {
    dateInput.value = new Date().toLocaleDateString("en-CA");
}


// Expense breakdown chart
function createExpenseChart(categories, totals) {
    const canvas = document.getElementById("expenseChart");

    if (!canvas) return;

    new Chart(canvas, {
        type: "doughnut",

        data: {
            labels: categories,

            datasets: [{
                data: totals,
                backgroundColor: [
                    "#38bdf8",
                    "#818cf8",
                    "#34d399",
                    "#fbbf24",
                    "#fb7185",
                    "#a78bfa",
                    "#2dd4bf",
                    "#f97316",
                    "#94a3b8"
                ],
                borderWidth: 0
            }]
        },

        options: {
            responsive: true,
            maintainAspectRatio: true,

            plugins: {
                legend: {
                    position: "bottom",
                    labels: {
                        color: "#cbd5e1",
                        padding: 15
                    }
                }
            }
        }
    });
}


// Income vs expenses chart
function createComparisonChart(income, expenses) {
    const canvas = document.getElementById("comparisonChart");

    if (!canvas) return;

    new Chart(canvas, {
        type: "bar",

        data: {
            labels: ["This Month"],

            datasets: [
                {
                    label: "Income",
                    data: [income],
                    backgroundColor: "#34d399",
                    borderRadius: 8
                },
                {
                    label: "Expenses",
                    data: [expenses],
                    backgroundColor: "#fb7185",
                    borderRadius: 8
                }
            ]
        },

        options: {
            responsive: true,
            maintainAspectRatio: true,

            plugins: {
                legend: {
                    labels: {
                        color: "#cbd5e1"
                    }
                }
            },

            scales: {
                x: {
                    ticks: {
                        color: "#cbd5e1"
                    },
                    grid: {
                        display: false
                    }
                },

                y: {
                    beginAtZero: true,
                    ticks: {
                        color: "#cbd5e1"
                    },
                    grid: {
                        color: "#334155"
                    }
                }
            }
        }
    });
}