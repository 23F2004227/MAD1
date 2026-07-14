const categoryCanvas = document.getElementById('categoryChart');
const bookingCanvas = document.getElementById('bookingChart');
const trekBookingCanvas = document.getElementById('trekBookingChart');

function parseData(element) {
    if (!element) {
        return { labels: [], values: [] };
    }
    const labels = element.dataset.labels ? JSON.parse(element.dataset.labels) : [];
    const values = element.dataset.values ? JSON.parse(element.dataset.values) : [];
    return { labels, values };
}

const categoryData = parseData(categoryCanvas);
const bookingData = parseData(bookingCanvas);
const trekBookingData = parseData(trekBookingCanvas);

if (categoryCanvas) {
    new Chart(categoryCanvas.getContext('2d'), {
        type: 'bar',
        data: {
            labels: categoryData.labels,
            datasets: [
                {
                    label: 'Number of Treks',
                    backgroundColor: 'rgba(54, 162, 235, 0.6)',
                    borderColor: 'rgba(54, 162, 235, 1)',
                    borderWidth: 1,
                    data: categoryData.values
                }
            ]
        },
        options: {
            responsive: true,
            scales: {
                y: {
                    beginAtZero: true,
                    precision: 0
                }
            }
        }
    });
}

if (bookingCanvas) {
    new Chart(bookingCanvas.getContext('2d'), {
        type: 'doughnut',
        data: {
            labels: bookingData.labels,
            datasets: [
                {
                    label: 'Booking Status',
                    backgroundColor: [
                        'rgba(255, 205, 86, 0.7)',
                        'rgba(75, 192, 192, 0.7)',
                        'rgba(255, 99, 132, 0.7)'
                    ],
                    borderColor: [
                        'rgba(255, 205, 86, 1)',
                        'rgba(75, 192, 192, 1)',
                        'rgba(255, 99, 132, 1)'
                    ],
                    borderWidth: 1,
                    data: bookingData.values
                }
            ]
        },
        options: {
            responsive: true
        }
    });
}

if (trekBookingCanvas) {
    new Chart(trekBookingCanvas.getContext('2d'), {
        type: 'bar',
        data: {
            labels: trekBookingData.labels,
            datasets: [
                {
                    label: 'Bookings per Trek',
                    backgroundColor: 'rgba(153, 102, 255, 0.6)',
                    borderColor: 'rgba(153, 102, 255, 1)',
                    borderWidth: 1,
                    data: trekBookingData.values
                }
            ]
        },
        options: {
            responsive: true,
            scales: {
                y: {
                    beginAtZero: true,
                    precision: 0
                }
            }
        }
    });
}