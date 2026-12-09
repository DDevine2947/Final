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