const categoryCanvas = document.getElementById('categoryChart');

const bookingCanvas = document.getElementById('bookingChart');

const trekBookingCanvas = document.getElementById('trekBookingChart');



// Category bar chart

if (categoryCanvas) {

    const categoryConfig = {

        type: 'bar',

        data: {

            labels: JSON.parse(categoryCanvas.dataset.labels),

            datasets: [

                {

                    label: 'Number of Treks',

                    data: JSON.parse(categoryCanvas.dataset.values),

                    borderWidth: 1

                }

            ]

        },


        options: {

            scales: {

                y: {

                    beginAtZero: true

                }

            }

        }

    };


    new Chart(categoryCanvas, categoryConfig);

}





// Booking status doughnut chart

if (bookingCanvas) {


    const bookingConfig = {


        type: 'doughnut',


        data: {


            labels: JSON.parse(bookingCanvas.dataset.labels),


            datasets: [

                {

                    label: 'Bookings',


                    data: JSON.parse(bookingCanvas.dataset.values),


                    hoverOffset: 4

                }

            ]

        }


    };


    new Chart(bookingCanvas, bookingConfig);


}





// Trek popularity bar chart


if (trekBookingCanvas) {


    const trekConfig = {


        type: 'bar',


        data: {


            labels: JSON.parse(trekBookingCanvas.dataset.labels),


            datasets: [

                {

                    label: 'Total Bookings',


                    data: JSON.parse(trekBookingCanvas.dataset.values),


                    borderWidth: 1

                }

            ]

        },


        options: {


            scales: {


                y: {


                    beginAtZero: true

                }

            }


        }


    };


    new Chart(trekBookingCanvas, trekConfig);


}