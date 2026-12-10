document.addEventListener('DOMContentLoaded', function() {

    document.addEventListener('submit', function(event) {
        if (event.target.matches('.review-form')) {
            event.preventDefault();

            const form = event.target;
            const reviewUrl = form.dataset.reviewUrl;
            const formData = new FormData(form);
            const message = form.querySelector('.review-message');

            fetch(reviewUrl, {
                method: 'POST',
                body: formData
            })
            .then(response => response.json())
            .then(data => {
                if (data.error) {
                    message.textContent = data.error;
                } else {
                    message.textContent = data.message;
                    form.reset();
                }
            })
            .catch(error => {
                console.error(error);
                message.textContent = 'Your form was wrong, Please try again';
            });
        }
    });
});

//analytics dashboard
const totalOrders = document.querySelector('#totalOrders');

if (totalOrders) {

    fetch('/home/analytics-data/' + window.location.search)
        .then(response => response.json())
        .then(data => {
            document.querySelector('#totalOrders').textContent = data.total_orders;
            document.querySelector('#totalRevenue').textContent = '$' + data.total_revenue.toFixed(2);
            document.querySelector('#topProducts').textContent = data.top_products.map(product => product.product__name + ' - ' + product.total_sold + ' sold').join(', ') || 'No sales yet';
            document.querySelector('#topRated').textContent = data.top_rated.map(product => product.product__name + ' - ' + product.average_rating + ' stars').join(', ');
            document.querySelector('#topSearches').textContent = data.top_searches.map(search => search.search_query + ' - ' + search.total_searches + ' searches').join(', ');
            document.querySelector('#noSales').textContent = data.no_sales.map(product => product.name).join(', ') || 'All products have sales';
            document.querySelector('#newUsers').textContent = data.new_users.map(user => user['date_joined__date'] + ' - ' + user.total_users + ' users').join(', ');

            const chartCanvas = document.querySelector('#ordersRevenueChart');

            if (chartCanvas) {
                const labels = data.daily_orders.map(order => order.order_date);
                const orders = data.daily_orders.map(order => order.total_orders);
                const revenue = data.daily_orders.map(order => Number(order.total_revenue));

                new Chart(chartCanvas, {
                    type: 'bar',
                    data: {
                        labels: labels,
                        datasets: [
                            {
                                label: 'Orders',
                                data: orders,
                                yAxisID: 'y'
                            },
                            {
                                label: 'Revenue',
                                data: revenue,
                                yAxisID: 'y1'
                            }
                        ]
                    },
                    options: {
                        responsive: true,
                        scales: {
                            y: {
                                beginAtZero: true,
                                position: 'left',
                                title: {
                                    display: true,
                                    text: 'Orders'
                                }
                            },
                            y1: {
                                beginAtZero: true,
                                position: 'right',
                                grid: {
                                    drawOnChartArea: false
                                },
                                title: {
                                    display: true,
                                    text: 'Revenue'
                                }
                            }
                        }
                    }
                });
            }
        })
        .catch(error => {
            console.error('error loading analytics:', error);
        });
}